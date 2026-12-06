"""Private service storage and an exclusive lock for each job directory."""

import argparse
from functools import lru_cache
import os
from pathlib import Path
import stat
import sys
import tempfile

WINDOWS = sys.platform == 'win32'

if WINDOWS:
    import msvcrt
    import pywintypes
    import win32api
    import win32con
    import win32file
    import win32security
else:
    import fcntl


@lru_cache(maxsize=1)
def _trusted_windows_sids():
    token = win32security.OpenProcessToken(win32api.GetCurrentProcess(), win32con.TOKEN_QUERY)
    try:
        user, _ = win32security.GetTokenInformation(token, win32security.TokenUser)
    finally:
        token.Close()
    return (win32security.ConvertSidToStringSid(user), 'S-1-5-18', 'S-1-5-32-544')


def _windows_path(path, *, missing=False):
    path = Path(path).expanduser().absolute()
    if len(path.drive) != 2 or any(':' in part for part in path.parts[1:]):
        raise ValueError('se requiere una ruta local sin flujos alternativos')
    for item in (*reversed(path.parents), path):
        try:
            attributes = item.lstat().st_file_attributes
        except FileNotFoundError:
            if missing and item == path:
                break
            raise
        if attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise ValueError('ruta con punto de reanálisis')
    return path


def _check_windows_acl(path, *, owner_rights=False):
    try:
        security = win32security.GetNamedSecurityInfo(
            str(path), win32security.SE_FILE_OBJECT,
            win32security.OWNER_SECURITY_INFORMATION | win32security.DACL_SECURITY_INFORMATION,
        )
    except pywintypes.error as exc:
        raise ValueError('no se pudo verificar la DACL NTFS') from exc
    owner = win32security.ConvertSidToStringSid(security.GetSecurityDescriptorOwner())
    acl = security.GetSecurityDescriptorDacl()
    trusted = _trusted_windows_sids()
    if owner not in trusted or acl is None:
        raise ValueError('propietario o DACL NTFS no permitido')
    if owner_rights:
        # CPython 3.12.10 uses the OWNER RIGHTS SID for mkdir(mode=0o700).
        trusted = (*trusted, 'S-1-3-4')
    for index in range(acl.GetAceCount()):
        header, _, sid = acl.GetAce(index)
        if header[0] == win32security.ACCESS_DENIED_ACE_TYPE:
            continue
        if header[0] != win32security.ACCESS_ALLOWED_ACE_TYPE or win32security.ConvertSidToStringSid(sid) not in trusted:
            raise ValueError('DACL NTFS concede acceso a una identidad no permitida')


def require_private(path, *, directory=False, container=False, owner_rights=False):
    """Check type, ownership and permissions before using existing state."""
    path = Path(path)
    if WINDOWS:
        path = _windows_path(path)
        if container:
            require_private(path.parent, directory=True)
    info = path.lstat()
    right_type = stat.S_ISDIR(info.st_mode) if directory else stat.S_ISREG(info.st_mode)
    if not right_type or (not directory and info.st_nlink != 1):
        raise ValueError('tipo o enlaces de archivo no permitidos')
    if WINDOWS:
        _check_windows_acl(path, owner_rights=owner_rights)
    elif info.st_mode & 0o077:
        raise ValueError('permisos privados requeridos (0700/0600)')
    return path


def create_private_directory(path):
    path = Path(path)
    if WINDOWS:
        path = _windows_path(path, missing=True)
        if win32file.GetDriveType(path.anchor) != win32con.DRIVE_FIXED or win32api.GetVolumeInformation(path.anchor)[-1] != 'NTFS':
            raise ValueError('se requiere un volumen NTFS local fijo')
        grants = ''.join(f'(A;OICI;FA;;;{sid})' for sid in dict.fromkeys(_trusted_windows_sids()))
        attrs = pywintypes.SECURITY_ATTRIBUTES()
        attrs.SECURITY_DESCRIPTOR = win32security.ConvertStringSecurityDescriptorToSecurityDescriptor(
            'D:P' + grants, win32security.SDDL_REVISION_1,
        )
        try:
            win32file.CreateDirectory(str(path), attrs)
        except pywintypes.error as exc:
            if exc.winerror == 183:
                raise FileExistsError(path) from exc
            raise
    else:
        path.mkdir(mode=0o700)
    return require_private(path, directory=True)


def job_root(path):
    path = Path(path).expanduser()
    if WINDOWS:
        path = _windows_path(path, missing=True)
        require_private(path.parent, directory=True)
        try:
            create_private_directory(path)
        except FileExistsError:
            pass
    else:
        if path.is_symlink():
            raise ValueError('job directory cannot be a symlink')
        path = path.resolve()
        path.mkdir(mode=0o700, parents=True, exist_ok=True)
    return require_private(path, directory=True)


def lock_jobs(root):
    path = root / '.service.lock'
    flags = os.O_RDWR | getattr(os, 'O_BINARY', 0)
    try:
        fd = os.open(path, flags | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError:
        require_private(path)
        fd = os.open(path, flags | getattr(os, 'O_NOFOLLOW', 0))
    lock = os.fdopen(fd, 'r+b')
    try:
        require_private(path)
        if WINDOWS:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    except (OSError, ValueError) as exc:
        lock.close()
        raise ValueError('another service already owns this job directory') from exc
    return lock


def write_metadata(path, text):
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(
            mode='w', encoding='utf-8', dir=path.parent, prefix='.fm1-meta-', suffix='.tmp', delete=False,
        ) as stream:
            temporary = Path(stream.name)
            stream.write(text)
            stream.flush()
            os.fsync(stream.fileno())
        require_private(temporary)
        os.replace(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory')
    create_private_directory(parser.parse_args().directory)
