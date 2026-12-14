// Native Google Apps Script, standalone private project owned by Jose.
 // Synthetic Drive roundtrip only. No external URL, token, trigger or deployment.
function fm1DriveProbe() {
  const expectedOwner = PropertiesService.getScriptProperties().getProperty('FM1_OWNER_EMAIL');
  if (!expectedOwner || Session.getEffectiveUser().getEmail().toLowerCase() !== expectedOwner.toLowerCase()) {
    throw new Error('OWNER_NOT_VERIFIED');
  }
  const lock = LockService.getScriptLock();
  if (!lock.tryLock(5000)) throw new Error('BUSY');
  try {
    let dir = DriveApp.getRootFolder();
    for (const name of ['FM1_FILES', 'FIRMWARE LAB', '02-QUARANTINE']) {
      const folders = dir.getFoldersByName(name);
      if (!folders.hasNext()) throw new Error('FOLDER_NOT_FOUND');
      dir = folders.next();
      if (folders.hasNext()) throw new Error('AMBIGUOUS_FOLDER');
    }
    const owner = dir.getOwner();
    if (!owner || owner.getEmail().toLowerCase() !== expectedOwner.toLowerCase() ||
        dir.getSharingAccess() !== DriveApp.Access.PRIVATE ||
        dir.getEditors().some(u => u.getEmail().toLowerCase() !== expectedOwner.toLowerCase()) ||
        dir.getViewers().some(u => u.getEmail().toLowerCase() !== expectedOwner.toLowerCase())) {
      throw new Error('DESTINATION_NOT_PRIVATE_OWNER');
    }
    const bytes = [70,77,49,0,1,-1];
    const expected = '36912d1fbc28fac5833812185ec56913e387cfac9944b664136ecd06e15ebef6';
    function sha(b) {
      return Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256, b)
        .map(n => ('0' + (n & 255).toString(16)).slice(-2)).join('');
    }
    if (sha(bytes) !== expected) throw new Error('SELF_TEST_FAILED');
    const name = 'FM1-NATIVE-F02-PROBE-v1.bin';
    const matches = dir.getFilesByName(name);
    let file, state;
    if (matches.hasNext()) {
      file = matches.next();
      if (matches.hasNext()) throw new Error('DUPLICATE_PROBE');
      state = 'VERIFIED_EXISTING';
    } else {
      file = dir.createFile(Utilities.newBlob(bytes, 'application/octet-stream', name));
      state = 'VERIFIED_NEW';
    }
    const actual = DriveApp.getFileById(file.getId()).getBlob().getBytes();
    if (actual.length !== bytes.length || sha(actual) !== expected) {
      throw new Error('INTEGRITY_CONFLICT');
    }
    const result = {state:state, bytes:actual.length, sha256:expected};
    console.log(JSON.stringify(result));
    return result;
  } finally { lock.releaseLock(); }
}
