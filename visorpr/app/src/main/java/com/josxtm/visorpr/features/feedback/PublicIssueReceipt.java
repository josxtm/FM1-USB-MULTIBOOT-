package com.josxtm.visorpr.features.feedback;

import org.json.JSONException;
import org.json.JSONObject;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.util.UUID;
import javax.net.ssl.HttpsURLConnection;

final class PublicIssueReceipt {
    static final String REPO = "josxtm/FM1-USB-MULTIBOOT-";
    static final String ISSUES = "https://github.com/" + REPO + "/issues/";
    private static final String API = "https://api.github.com/repos/" + REPO;

    static int number(String reference) {
        String value = reference.trim();
        if (value.startsWith(ISSUES)) value = value.substring(ISSUES.length());
        if (!value.matches("[1-9][0-9]{0,9}")) throw new IllegalArgumentException();
        return Integer.parseInt(value);
    }

    static long check(String json, UUID note, int number) throws JSONException {
        JSONObject row = new JSONObject(json);
        long id = row.getLong("id");
        if (id <= 0 || number <= 0 || row.has("pull_request") ||
                row.getInt("number") != number || !ISSUES.concat(String.valueOf(number)).equals(row.getString("html_url")) ||
                !API.equals(row.getString("repository_url")) || !("[VisorPR] " + note).equals(row.getString("title"))) {
            throw new IllegalArgumentException();
        }
        return id;
    }

    static long fetch(UUID note, int number) throws IOException, JSONException {
        if (number <= 0) throw new IllegalArgumentException();
        HttpsURLConnection connection = (HttpsURLConnection) new URL(API + "/issues/" + number).openConnection();
        try {
            connection.setInstanceFollowRedirects(false);
            connection.setConnectTimeout(10000);
            connection.setReadTimeout(10000);
            connection.setRequestProperty("Accept", "application/vnd.github+json");
            if (connection.getResponseCode() != 200) throw new IOException();
            try (InputStream input = connection.getInputStream()) {
                ByteArrayOutputStream data = new ByteArrayOutputStream();
                byte[] buffer = new byte[8192];
                int count;
                while ((count = input.read(buffer)) != -1) {
                    if (data.size() + count > 1048576) throw new IOException();
                    data.write(buffer, 0, count);
                }
                return check(new String(data.toByteArray(), StandardCharsets.UTF_8), note, number);
            }
        } finally {
            connection.disconnect();
        }
    }

    private PublicIssueReceipt() {}
}
