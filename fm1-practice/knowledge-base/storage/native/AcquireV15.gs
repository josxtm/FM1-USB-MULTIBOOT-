// Standalone native acquisition pilot. No triggers, hardware access or arbitrary URLs.
function fm1AcquireV15() {
  const sha = 'db1642b2b6fa5c2cccb11ffd13878068bb28601678d3644049f99dc40e7edb8a';
  const size = 699956;
  const name = 'FM-1_015.fwsc';
  const url = 'https://raw.githubusercontent.com/m-vave/fm1_open/4c7496daac04a95ff10d1afdcc8f9ead2dbabc41/sdk/firmware/FM-1_015.fwsc';
  const owner = Session.getEffectiveUser().getEmail().toLowerCase();
  if (!owner) throw new Error('OWNER_NOT_VERIFIED');
  function hash(bytes) {
    return Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256, bytes)
      .map(n => ('0' + (n & 255).toString(16)).slice(-2)).join('');
  }
  function checkPrivate(dir) {
    if (!dir.getOwner() || dir.getOwner().getEmail().toLowerCase() !== owner ||
        dir.getSharingAccess() !== DriveApp.Access.PRIVATE ||
        dir.getEditors().some(u => u.getEmail().toLowerCase() !== owner) ||
        dir.getViewers().some(u => u.getEmail().toLowerCase() !== owner)) {
      throw new Error('FOLDER_NOT_PRIVATE');
    }
    return dir;
  }
  function child(parent, name, create) {
    const matches = parent.getFoldersByName(name);
    if (!matches.hasNext()) {
      if (!create) throw new Error('FOLDER_NOT_FOUND');
      return checkPrivate(parent.createFolder(name));
    }
    const dir = matches.next();
    if (matches.hasNext()) throw new Error('DUPLICATE_FOLDER');
    return checkPrivate(dir);
  }
  const lock = LockService.getScriptLock();
  lock.waitLock(5000);
  try {
    let dir = DriveApp.getRootFolder();
    for (const part of ['FM1_FILES', 'FIRMWARE LAB', '01-ORIGINALS']) {
      dir = child(dir, part, false);
    }
    const response = UrlFetchApp.fetch(url, {
      method: 'get', followRedirects: false, muteHttpExceptions: true
    });
    if (response.getResponseCode() !== 200) throw new Error('SOURCE_HTTP_ERROR');
    const bytes = response.getContent();
    if (bytes.length !== size || hash(bytes) !== sha) throw new Error('SOURCE_INTEGRITY_ERROR');
    for (const part of ['m-vave-v15', '015', sha]) dir = child(dir, part, true);
    const matches = dir.getFilesByName(name);
    let file, state;
    if (matches.hasNext()) {
      file = matches.next();
      if (matches.hasNext()) throw new Error('DUPLICATE_FILE');
      state = 'VERIFIED_EXISTING';
    } else {
      file = dir.createFile(Utilities.newBlob(bytes, 'application/octet-stream', name));
      state = 'VERIFIED_NEW';
    }
    const readback = DriveApp.getFileById(file.getId());
    if (!readback.getOwner() || readback.getOwner().getEmail().toLowerCase() !== owner ||
        readback.getSharingAccess() !== DriveApp.Access.PRIVATE ||
        readback.getEditors().some(u => u.getEmail().toLowerCase() !== owner) ||
        readback.getViewers().some(u => u.getEmail().toLowerCase() !== owner)) throw new Error('FILE_NOT_PRIVATE');
    const actual = readback.getBlob().getBytes();
    if (actual.length !== size || hash(actual) !== sha) throw new Error('READBACK_INTEGRITY_ERROR');
    console.log(JSON.stringify({state:state, filename:name, bytes:actual.length, sha256:sha}));
  } finally { lock.releaseLock(); }
}
