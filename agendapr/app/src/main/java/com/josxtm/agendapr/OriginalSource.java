package com.josxtm.agendapr;

import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.HashMap;
import java.util.Collections;
import java.util.Locale;
import java.util.Map;
import java.util.zip.ZipEntry;
import java.util.zip.ZipInputStream;

/** Accept only the reviewed private AgendaPR revision derived from the owner-supplied v24 original. */
final class OriginalSource {
    static final int MAX_ARCHIVE = 1000000;
    static final int MAX_MEMBER = 1000000;
    static final String ZIP_SHA = "dc6380d51f73fa8c6016d30022ec1de874b08877aab8fb86db11cc789a5d834e";
    static final Map<String,String> MEMBERS;
    static {
        Map<String,String> members = new HashMap<>();
        members.put("index.html","81b24931b079c7d42e060c39fe46011362184e3125af351ab9f33e50ce649db7");
        members.put("coordination-events.json","086f422c864e978f56837724e4cd5afef5f3fa1f379303f54d2e3d6cbd8d36c2");
        MEMBERS = Collections.unmodifiableMap(members);
    }
    private OriginalSource() {}
    static String sha(byte[] data) {
        try {
            byte[] digest = MessageDigest.getInstance("SHA-256").digest(data);
            StringBuilder result = new StringBuilder(64);
            for (byte b : digest) result.append(String.format(Locale.ROOT,"%02x",b & 255));
            return result.toString();
        } catch(NoSuchAlgorithmException e) { throw new AssertionError(e); }
    }
    static byte[] readBounded(InputStream input,int limit) throws IOException {
        ByteArrayOutputStream out=new ByteArrayOutputStream();
        byte[] buffer=new byte[8192];
        for(int n;(n=input.read(buffer))!=-1;) {
            if(n==0) throw new IOException("Empty read");
            if(n>limit-out.size()) throw new IOException("File exceeds size limit");
            out.write(buffer,0,n);
        }
        return out.toByteArray();
    }
    static Map<String,byte[]> verify(byte[] archive) throws IOException {
        return verifyExact(archive,ZIP_SHA,MEMBERS);
    }
    // Testable verifier; production always calls verify() with the fixed owner digests.
    static Map<String,byte[]> verifyExact(byte[] archive,String expected,Map<String,String> members) throws IOException {
        if(archive.length>MAX_ARCHIVE || !expected.equals(sha(archive))) throw new IOException("ZIP SHA-256 mismatch");
        Map<String,byte[]> result=new HashMap<>();
        try(ZipInputStream zip=new ZipInputStream(new ByteArrayInputStream(archive))) {
            for(ZipEntry e;(e=zip.getNextEntry())!=null;) {
                String name=e.getName();
                if(e.isDirectory() || !members.containsKey(name) || result.containsKey(name))
                    throw new IOException("Unexpected ZIP member");
                byte[] data=readBounded(zip,MAX_MEMBER);
                if(!members.get(name).equals(sha(data))) throw new IOException("Member SHA-256 mismatch");
                result.put(name,data);
                zip.closeEntry();
            }
        }
        if(!result.keySet().equals(members.keySet())) throw new IOException("Missing member");
        return result;
    }
}
