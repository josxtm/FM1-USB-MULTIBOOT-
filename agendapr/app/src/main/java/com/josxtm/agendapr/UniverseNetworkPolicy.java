package com.josxtm.agendapr;

import java.net.URI;

/** Exact read-only Universe API allowlist; no credentials or arbitrary repository paths. */
final class UniverseNetworkPolicy {
    private static final String REPO = "/repos/josxtm/FM1-USB-MULTIBOOT-";
    private UniverseNetworkPolicy() {}
    static boolean allows(String url) {
        try {
            URI u = URI.create(url);
            if (!"https".equals(u.getScheme()) || !"api.github.com".equals(u.getHost()) ||
                u.getRawUserInfo()!=null || (u.getPort()!=-1 && u.getPort()!=443) ||
                u.getRawFragment()!=null) return false;
            String path=u.getRawPath(), query=u.getRawQuery();
            if ((REPO+"/commits/main").equals(path)) return query==null;
            return (REPO+"/contents/FM1-UNIVERSE.json").equals(path) &&
                query!=null && query.matches("ref=[a-f0-9]{40}");
        } catch (IllegalArgumentException | NullPointerException e) { return false; }
    }
}
