package com.josxtm.visorpr.features.feedback;

import static org.junit.Assert.*;
import org.json.JSONObject;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.RobolectricTestRunner;
import java.util.UUID;

@RunWith(RobolectricTestRunner.class)
public class PublicIssueReceiptTest {
    private final UUID note = UUID.randomUUID();

    private JSONObject issue() throws Exception {
        return new JSONObject().put("id", 10000000000L).put("number", 42)
                .put("repository_url", "https://api.github.com/repos/" + PublicIssueReceipt.REPO)
                .put("html_url", PublicIssueReceipt.ISSUES + "42").put("title", "[VisorPR] " + note);
    }

    @Test public void acceptsNumberAndCanonicalUrl() {
        assertEquals(42, PublicIssueReceipt.number(" 42 "));
        assertEquals(42, PublicIssueReceipt.number(PublicIssueReceipt.ISSUES + "42"));
    }

    @Test public void rejectsForeignAndMalformedReferences() {
        for (String ref : new String[]{"", "0", "9999999999", "-42", "42?a", "https://example.com/issues/42",
                "https://github.com/josxtm/another/issues/42", PublicIssueReceipt.ISSUES + "42#fragment"}) {
            assertThrows(IllegalArgumentException.class, () -> PublicIssueReceipt.number(ref));
        }
    }

    @Test public void returnsStableIssueId() throws Exception {
        assertEquals(10000000000L, PublicIssueReceipt.check(issue().toString(), note, 42));
    }

    @Test public void rejectsInconsistentEvidence() throws Exception {
        for (JSONObject bad : new JSONObject[]{issue().put("pull_request", new JSONObject()),
                issue().put("title", "[VisorPR] " + UUID.randomUUID()), issue().put("number", 13),
                issue().put("id", 0), issue().put("html_url", PublicIssueReceipt.ISSUES + "13"),
                issue().put("repository_url", "https://api.github.com/repos/example/other")}) {
            assertThrows(IllegalArgumentException.class, () -> PublicIssueReceipt.check(bad.toString(), note, 42));
        }
    }
}
