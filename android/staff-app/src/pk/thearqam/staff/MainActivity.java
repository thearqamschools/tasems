package pk.thearqam.staff;

import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.graphics.Color;
import android.content.pm.PackageManager;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.view.KeyEvent;
import android.view.View;
import android.view.Window;
import android.webkit.CookieManager;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceError;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;

/**
 * TASEMS Staff (project lead, 1–3 Dec 2026): opens TASEMS's staff pages full screen. Everything shown comes from
 * TASEMS; nothing personal is kept on the phone except the sign-in cookie. Links to other sites, phone numbers and
 * files open in the phone's own apps.
 */
public class MainActivity extends Activity {
    static final String HOST = "tasems.thearqamschools.com";
    static final String START = "https://" + HOST + "/staff-app/";
    static String agent = "TASEMSStaff/1.1";
    static final int PICK_FILE = 7;
    static final int ASK_NOTIFY = 8;
    static final String NOTIFY = "android.permission.POST_NOTIFICATIONS";

    WebView web;
    ValueCallback<Uri[]> pending;

    @Override
    protected void onCreate(Bundle saved) {
        super.onCreate(saved);
        Window w = getWindow();
        w.setStatusBarColor(Color.rgb(0x3e, 0x40, 0x95));
        w.setNavigationBarColor(Color.WHITE);
        web = new WebView(this);
        setContentView(web);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setAllowFileAccess(false);
        s.setMediaPlaybackRequiresUserGesture(true);
        s.setUserAgentString(s.getUserAgentString() + " TASEMSStaff/1.1");
        agent = s.getUserAgentString(); // the share bridge sends the same, so Cloudflare treats it like the app
        CookieManager.getInstance().setAcceptCookie(true);
        web.setWebViewClient(new WebViewClient() {
            @Override
            @SuppressWarnings("deprecation")
            public boolean shouldOverrideUrlLoading(WebView view, String url) {
                Uri u = Uri.parse(url);
                if ("https".equals(u.getScheme()) && HOST.equals(u.getHost())) {
                    return false; // TASEMS stays inside the app
                }
                openOutside(u);
                return true;
            }

            @Override
            public void onReceivedError(WebView view, WebResourceRequest req, WebResourceError err) {
                if (req.isForMainFrame()) {
                    view.loadUrl("file:///android_asset/offline.html");
                }
            }

            @Override
            public void onPageFinished(WebView view, String url) {
                CookieManager.getInstance().flush(); // stays signed in after the app is closed
            }
        });
        web.setWebChromeClient(new WebChromeClient() {
            @Override
            public boolean onShowFileChooser(WebView view, ValueCallback<Uri[]> callback, FileChooserParams params) {
                if (pending != null) {
                    pending.onReceiveValue(null);
                }
                pending = callback;
                Intent pick = new Intent(Intent.ACTION_GET_CONTENT);
                pick.addCategory(Intent.CATEGORY_OPENABLE);
                pick.setType("image/*");
                try {
                    startActivityForResult(Intent.createChooser(pick, "Photo"), PICK_FILE);
                } catch (ActivityNotFoundException e) {
                    pending = null;
                    return false;
                }
                return true;
            }
        });
        web.setDownloadListener(new android.webkit.DownloadListener() {
            @Override
            public void onDownloadStart(String url, String agent, String disposition, String mime, long length) {
                openOutside(Uri.parse(url)); // PDFs (e.g. a result card) open in the phone's own viewer
            }
        });
        web.addJavascriptInterface(new ShareBridge(this), "TASEMSApp"); // R77: share a result sheet to WhatsApp
        web.setOverScrollMode(View.OVER_SCROLL_NEVER);
        if (saved != null) {
            web.restoreState(saved);
        } else {
            web.loadUrl(START);
        }
        // R74: substitute-lecture notices every 15 minutes in the background (Android 13+ asks once to allow them)
        NoticeJob.schedule(this);
        if (Build.VERSION.SDK_INT >= 33 && checkSelfPermission(NOTIFY) != PackageManager.PERMISSION_GRANTED) {
            requestPermissions(new String[] {NOTIFY}, ASK_NOTIFY);
        }
    }

    @Override
    protected void onNewIntent(Intent intent) {
        super.onNewIntent(intent);
        if (intent != null && intent.getStringExtra("open") != null) {
            web.loadUrl(START); // a tapped notice opens Today, where it shows with "OK, seen"
        }
    }

    void openOutside(Uri u) {
        try {
            startActivity(new Intent(Intent.ACTION_VIEW, u));
        } catch (ActivityNotFoundException e) {
            // nothing on the phone can open it
        }
    }

    @Override
    protected void onActivityResult(int request, int result, Intent data) {
        if (request == PICK_FILE && pending != null) {
            Uri[] picked = WebChromeClient.FileChooserParams.parseResult(result, data);
            pending.onReceiveValue(picked);
            pending = null;
            return;
        }
        super.onActivityResult(request, result, data);
    }

    @Override
    public boolean onKeyDown(int keyCode, KeyEvent event) {
        if (keyCode == KeyEvent.KEYCODE_BACK && web.canGoBack()) {
            web.goBack();
            return true;
        }
        return super.onKeyDown(keyCode, event);
    }

    @Override
    protected void onSaveInstanceState(Bundle out) {
        super.onSaveInstanceState(out);
        web.saveState(out);
    }

    @Override
    protected void onPause() {
        super.onPause();
        CookieManager.getInstance().flush();
    }
}
