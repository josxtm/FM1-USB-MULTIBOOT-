package com.josxtm.agendapr;
import org.junit.Test;
import static org.junit.Assert.*;

public class UniverseNetworkPolicyTest {
    private static final String API="https://api.github.com/repos/josxtm/FM1-USB-MULTIBOOT-";
    private static final String SHA="0123456789abcdef0123456789abcdef01234567";
    @Test public void exactCommit(){assertTrue(UniverseNetworkPolicy.allows(API+"/commits/main"));}
    @Test public void pinnedContents(){assertTrue(UniverseNetworkPolicy.allows(API+"/contents/FM1-UNIVERSE.json?ref="+SHA));}
    @Test public void rejectUnpinned(){assertFalse(UniverseNetworkPolicy.allows(API+"/contents/FM1-UNIVERSE.json?ref=main"));}
    @Test public void rejectOtherPath(){assertFalse(UniverseNetworkPolicy.allows(API+"/contents/AGENTS.md?ref="+SHA));}
    @Test public void rejectOtherHost(){assertFalse(UniverseNetworkPolicy.allows(API.replace("api.github.com","example.com")+"/commits/main"));}
    @Test public void rejectUserInfo(){assertFalse(UniverseNetworkPolicy.allows(API.replace("https://","https://user@")+"/commits/main"));}
    @Test public void rejectHttp(){assertFalse(UniverseNetworkPolicy.allows(API.replace("https:","http:")+"/commits/main"));}
    @Test public void rejectExtraQuery(){assertFalse(UniverseNetworkPolicy.allows(API+"/contents/FM1-UNIVERSE.json?ref="+SHA+"&token=x"));}
    @Test public void rejectTraversal(){assertFalse(UniverseNetworkPolicy.allows(API+"/contents/../commits/main"));}
    @Test public void rejectMalformedRef(){assertFalse(UniverseNetworkPolicy.allows(API+"/contents/FM1-UNIVERSE.json?ref=abcd"));}
    @Test public void rejectCommitQueryAndFragment(){assertFalse(UniverseNetworkPolicy.allows(API+"/commits/main?x=1"));assertFalse(UniverseNetworkPolicy.allows(API+"/commits/main#x"));}
}
