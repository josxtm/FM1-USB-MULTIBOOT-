package com.josxtm.agendapr;

import android.app.Activity;
import android.content.Intent;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.util.AtomicFile;
import android.view.View;
import android.view.WindowInsets;
import android.view.WindowInsetsController;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Button;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.TextView;
import java.io.ByteArrayInputStream;
import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.util.Collections;
import java.util.Map;

/** Shell only: original Agenda bytes are imported once and never rewritten. */
public final class MainActivity extends Activity {
    private static final String LOCAL="appassets.androidplatform.net";
    private static final String PREFIX="/agenda/";
    private static final String START="https://"+LOCAL+PREFIX+"index.html";
    private static final String REPO="/repos/josxtm/FM1-USB-MULTIBOOT-/pulls";
    private static final String DATA="/josxtm/FM1-USB-MULTIBOOT-/fm1-dashboard-status/dashboard/data/";
    private static final int PICK=210;
    private FrameLayout root;
    private WebView web;
    private View customView;
    private WebChromeClient.CustomViewCallback customCallback;
    private boolean foreground, immersive;
    private boolean checkingFallback;
    private final Handler ui=new Handler(Looper.getMainLooper());
    private AtomicFile storage;
    private Map<String,byte[]> source;

    private static boolean httpsHost(Uri u,String host) {
        return "https".equals(u.getScheme()) && host.equals(u.getHost()) &&
            u.getUserInfo()==null && (u.getPort()==-1 || u.getPort()==443);
    }
    private static boolean localEntry(Uri u) {
        return httpsHost(u,LOCAL) && (PREFIX+"index.html").equals(u.getEncodedPath()) && u.getQuery()==null;
    }
    private static boolean allowedNetwork(Uri u) {
        if(httpsHost(u,"api.github.com")) return UniverseNetworkPolicy.allows(u.toString()) || (REPO.equals(u.getEncodedPath()) &&
            "state=all&per_page=100&sort=updated&direction=desc".equals(u.getEncodedQuery()));
        if(httpsHost(u,"raw.githubusercontent.com")) {
            String p=u.getEncodedPath();
            if(p==null || !p.startsWith(DATA)) return false;
            String name=p.substring(DATA.length());
            return name.equals("schedules.json") || name.matches("status/(analyzer|knowledge-radar|agenda|practice|wifi)\\.json");
        }
        return false;
    }
    private static WebResourceResponse error(int code,String msg) {
        return new WebResourceResponse("text/plain","UTF-8",code,msg,Collections.emptyMap(),new ByteArrayInputStream(new byte[0]));
    }

    @Override public void onCreate(Bundle saved) {
        super.onCreate(saved);
        storage=new AtomicFile(new File(getNoBackupFilesDir(),"agendapr-v014.zip"));
        try {
            source=OriginalSource.verify(storage.readFully());
            openAgenda();
        } catch(IOException e) {
            showImport("Selecciona AgendaPR-v0.1.4-alpha-fuente-privada.zip. Se conservan las fuentes anteriores y las preferencias del mapa.");
        }
    }
    private void showImport(String message) {
        LinearLayout panel=new LinearLayout(this);
        panel.setOrientation(LinearLayout.VERTICAL);
        panel.setGravity(android.view.Gravity.CENTER);
        int padding=(int)(24*getResources().getDisplayMetrics().density);
        panel.setPadding(padding,padding,padding,padding);
        TextView title=new TextView(this);
        title.setText("AgendaPR"); title.setTextSize(28);
        TextView body=new TextView(this);
        body.setText(message);
        Button pick=new Button(this);
        pick.setText("Importar revisión AgendaPR 0.1.4");
        pick.setOnClickListener(v -> {
            Intent intent=new Intent(Intent.ACTION_OPEN_DOCUMENT);
            intent.addCategory(Intent.CATEGORY_OPENABLE);
            intent.setType("*/*");
            intent.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
            try { startActivityForResult(intent,PICK); }
            catch(android.content.ActivityNotFoundException e) { body.setText("No hay selector de archivos disponible."); }
        });
        panel.addView(title); panel.addView(body); panel.addView(pick);
        setContentView(panel);
    }
    @Override protected void onActivityResult(int request,int result,Intent data) {
        super.onActivityResult(request,result,data);
        if(request!=PICK || result!=RESULT_OK || data==null || data.getData()==null || web!=null) return;
        try(InputStream input=getContentResolver().openInputStream(data.getData())) {
            if(input==null) throw new IOException("Missing input");
            byte[] archive=OriginalSource.readBounded(input,OriginalSource.MAX_ARCHIVE);
            Map<String,byte[]> verified=OriginalSource.verify(archive);
            FileOutputStream out=storage.startWrite();
            try { out.write(archive); storage.finishWrite(out); }
            catch(IOException | RuntimeException e) { storage.failWrite(out); throw e; }
            source=verified;
            openAgenda();
        } catch(IOException | RuntimeException e) {
            showImport("No es el ZIP verificado de AgendaPR 0.1.4 o no se ha podido leer. Selecciona el ZIP de revisión sin modificar.");
        }
    }

    private void openAgenda() {
        root=new FrameLayout(this);
        web=new WebView(this);
        root.addView(web,new FrameLayout.LayoutParams(-1,-1));
        if(Build.VERSION.SDK_INT>=30) {
            getWindow().setDecorFitsSystemWindows(false);
            root.setOnApplyWindowInsetsListener((v,insets)->{
                int types=WindowInsets.Type.displayCutout();
                if(!immersive) types|=WindowInsets.Type.systemBars();
                android.graphics.Insets safe=insets.getInsets(types);
                v.setPadding(safe.left,safe.top,safe.right,safe.bottom);
                return insets;
            });
        }
        setContentView(root);
        WebView.setWebContentsDebuggingEnabled(false);
        WebSettings settings=web.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setAllowFileAccess(false);
        settings.setAllowContentAccess(false);
        settings.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        settings.setSupportMultipleWindows(false);
        settings.setJavaScriptCanOpenWindowsAutomatically(false);
        settings.setBuiltInZoomControls(false);
        settings.setDisplayZoomControls(false);
        web.setWebViewClient(new WebViewClient() {
            @Override public WebResourceResponse shouldInterceptRequest(WebView view,WebResourceRequest request) {
                Uri u=request.getUrl();
                if(!"GET".equals(request.getMethod())) return error(403,"Forbidden");
                if(httpsHost(u,LOCAL)) {
                    String path=u.getEncodedPath();
                    String file=null,mime=null;
                    if((PREFIX+"index.html").equals(path)) { file="index.html";mime="text/html"; }
                    if((PREFIX+"coordination-events.json").equals(path)) { file="coordination-events.json";mime="application/json"; }
                    byte[] data=file==null?null:source.get(file);
                    return data==null?error(404,"Not Found"):new WebResourceResponse(mime,"UTF-8",new ByteArrayInputStream(data));
                }
                return allowedNetwork(u)?null:error(403,"Forbidden");
            }
            @Override public boolean shouldOverrideUrlLoading(WebView view,WebResourceRequest request) {
                Uri u=request.getUrl();
                if(localEntry(u)) return false;
                if(request.isForMainFrame() && request.hasGesture() && "https".equals(u.getScheme()) &&
                    u.getHost()!=null && u.getUserInfo()==null && (u.getPort()==-1||u.getPort()==443)) {
                    try { startActivity(new Intent(Intent.ACTION_VIEW,u)); }
                    catch(android.content.ActivityNotFoundException ignored) {}
                }
                return true;
            }
        });
        web.setWebChromeClient(new WebChromeClient() {
            @Override public void onShowCustomView(View view,CustomViewCallback callback) {
                if(customView!=null) { callback.onCustomViewHidden();return; }
                customView=view;customCallback=callback;
                web.setVisibility(View.GONE);
                root.addView(view,new FrameLayout.LayoutParams(-1,-1));
                setAgendaImmersive(true);
            }
            @Override public void onHideCustomView() { closeFullscreen(); }
        });
        web.loadUrl(START);
        scheduleFallback();
    }

    // Read the original CSS-fallback state at low frequency; no DOM edits or new renderer.
    private final Runnable fallback=new Runnable() {
        @Override public void run() {
            if(!foreground || web==null) return;
            if(customView==null && !checkingFallback && START.equals(web.getUrl())) {
                checkingFallback=true;
                web.evaluateJavascript("!!(document.body&&document.body.classList.contains('packet-map-fullscreen-open'))",value->{
                    checkingFallback=false;
                    if(foreground && web!=null && customView==null) setAgendaImmersive("true".equals(value));
                });
            }
            ui.postDelayed(this,500);
        }
    };
    private void scheduleFallback() { ui.removeCallbacks(fallback); if(foreground&&web!=null)ui.post(fallback); }
    private void setAgendaImmersive(boolean active) {
        if(immersive==active) return;
        immersive=active;
        applyBars();
    }
    private void applyBars() {
        if(Build.VERSION.SDK_INT>=30) {
            WindowInsetsController c=getWindow().getInsetsController();
            if(c!=null) {
                if(immersive) {
                    c.setSystemBarsBehavior(WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);
                    c.hide(WindowInsets.Type.systemBars());
                } else c.show(WindowInsets.Type.systemBars());
            }
            if(root!=null)root.requestApplyInsets();
        } else getWindow().getDecorView().setSystemUiVisibility(immersive?
            View.SYSTEM_UI_FLAG_FULLSCREEN|View.SYSTEM_UI_FLAG_HIDE_NAVIGATION|View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY:0);
    }
    private void closeFullscreen() {
        if(customView==null)return;
        View old=customView;
        WebChromeClient.CustomViewCallback callback=customCallback;
        customView=null;customCallback=null;
        root.removeView(old);web.setVisibility(View.VISIBLE);
        setAgendaImmersive(false);
        if(callback!=null) callback.onCustomViewHidden();
    }
    @Override public void onWindowFocusChanged(boolean focused) {
        super.onWindowFocusChanged(focused);
        if(focused&&immersive)applyBars();
    }
    @Override public void onBackPressed() {
        if(customView!=null){closeFullscreen();return;}
        if(web==null||!START.equals(web.getUrl())){super.onBackPressed();return;}
        web.evaluateJavascript("(function(){var b=document.getElementById('mapFullscreenBtn');if(b&&b.getAttribute('aria-expanded')==='true'){b.click();return true;}return false;})()",
            value->{if(!"true".equals(value))finish();});
    }
    @Override protected void onResume(){super.onResume();foreground=true;if(web!=null)web.onResume();scheduleFallback();}
    @Override protected void onPause(){foreground=false;ui.removeCallbacks(fallback);if(web!=null)web.onPause();super.onPause();}
    @Override protected void onDestroy(){
        ui.removeCallbacksAndMessages(null);closeFullscreen();setAgendaImmersive(false);
        if(web!=null){root.removeView(web);web.stopLoading();web.destroy();web=null;}
        super.onDestroy();
    }
}
