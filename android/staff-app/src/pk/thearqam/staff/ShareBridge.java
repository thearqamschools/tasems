package pk.thearqam.staff;

import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.ClipData;
import android.content.ClipDescription;
import android.content.Intent;
import android.content.pm.ResolveInfo;
import android.net.Uri;
import android.util.Base64;
import android.webkit.CookieManager;
import android.webkit.JavascriptInterface;
import android.widget.Toast;

import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;

/**
 * R77 (v1.1): "Share picture (WhatsApp)" on a class test result. The page calls TASEMSApp.shareFile(url, mime, name,
 * text); the file is fetched from TASEMS with the sign-in cookie, kept in the app's own cache, and handed to the
 * phone's share menu (WhatsApp, etc.) through {@link SharedFiles}. Only TASEMS's own https addresses are fetched.
 */
public class ShareBridge {
    final Activity activity;

    ShareBridge(Activity activity) {
        this.activity = activity;
    }

    @JavascriptInterface
    public void shareFile(final String url, final String mime, final String name, final String text) {
        final Uri u = Uri.parse(url == null ? "" : url);
        if (!"https".equals(u.getScheme()) || !MainActivity.HOST.equals(u.getHost())) {
            return;
        }
        final String safeName = clean(name);
        final String type = "application/pdf".equals(mime) ? "application/pdf" : "image/jpeg";
        activity.runOnUiThread(new Runnable() {
            @Override
            public void run() {
                Toast.makeText(activity, "…", Toast.LENGTH_SHORT).show();
            }
        });
        new Thread(new Runnable() {
            @Override
            public void run() {
                final File file = fetch(url, safeName);
                activity.runOnUiThread(new Runnable() {
                    @Override
                    public void run() {
                        if (file == null) {
                            Toast.makeText(activity, "Could not get the file. Check the internet.", Toast.LENGTH_LONG).show();
                            return;
                        }
                        share(file, type, safeName, text);
                    }
                });
            }
        }).start();
    }

    /**
     * R80 (v1.2, lead 17 Dec 2026): the file comes from the page itself (it is fetched inside the app's web view with
     * its own sign-in), so what is shared is exactly the picture or PDF on the screen. Before, the app fetched it
     * again by itself and could be given a web page instead, which WhatsApp sent as a document or refused ("The file
     * you picked was not a document").
     */
    @JavascriptInterface
    public void shareData(final String base64, final String mime, final String name, final String text) {
        final String type = "application/pdf".equals(mime) ? "application/pdf" : "image/jpeg";
        String n = clean(name);
        if ("application/pdf".equals(type) && !n.endsWith(".pdf")) {
            n = n + ".pdf";
        } else if ("image/jpeg".equals(type) && !n.endsWith(".jpg")) {
            n = n + ".jpg";
        }
        final String safeName = n;
        final File file = save(base64, safeName, type);
        activity.runOnUiThread(new Runnable() {
            @Override
            public void run() {
                if (file == null) {
                    Toast.makeText(activity, "Could not make the file. Please try again.", Toast.LENGTH_LONG).show();
                    return;
                }
                share(file, type, safeName, text);
            }
        });
    }

    File save(String base64, String name, String type) {
        try {
            byte[] data = Base64.decode(base64 == null ? "" : base64, Base64.DEFAULT);
            if (data.length == 0 || data.length > 15 * 1024 * 1024 || !looksRight(data, type)) {
                return null;
            }
            File dir = freshDir();
            if (dir == null) {
                return null;
            }
            File out = new File(dir, name);
            OutputStream os = new FileOutputStream(out);
            try {
                os.write(data);
            } finally {
                os.close();
            }
            return out;
        } catch (Exception e) {
            return null;
        }
    }

    /** A real PDF starts with "%PDF", a JPEG with FF D8: anything else (a web page) is never shared. */
    static boolean looksRight(byte[] d, String type) {
        if ("application/pdf".equals(type)) {
            return d.length > 4 && d[0] == '%' && d[1] == 'P' && d[2] == 'D' && d[3] == 'F';
        }
        return d.length > 2 && (d[0] & 0xff) == 0xff && (d[1] & 0xff) == 0xd8;
    }

    File freshDir() {
        File dir = new File(activity.getCacheDir(), "shared");
        if (!dir.isDirectory() && !dir.mkdirs()) {
            return null;
        }
        File[] old = dir.listFiles();
        if (old != null) {
            for (File f : old) {
                f.delete(); // only the latest shared file is kept
            }
        }
        return dir;
    }

    void share(File file, String type, String safeName, String text) {
        Uri shared = SharedFiles.uriFor(file);
        Intent send = new Intent(Intent.ACTION_SEND);
        send.setType(type);
        send.putExtra(Intent.EXTRA_STREAM, shared);
        // R80: the clip says what the file is (a picture or a PDF); a "raw URI" clip made WhatsApp treat it as text.
        send.setClipData(new ClipData(new ClipDescription(safeName, new String[] {type}), new ClipData.Item(shared)));
        // Lead, 15 Dec 2026: WhatsApp reads the file again after Send, when the one-time grant of the share menu may
        // be gone, so every app that can receive it gets a lasting read grant for this one file.
        for (ResolveInfo r : activity.getPackageManager().queryIntentActivities(send, 0)) {
            activity.grantUriPermission(r.activityInfo.packageName, shared, Intent.FLAG_GRANT_READ_URI_PERMISSION);
        }
        if (text != null && text.length() > 0) {
            send.putExtra(Intent.EXTRA_TEXT, text);
        }
        send.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
        try {
            activity.startActivity(Intent.createChooser(send, "Share"));
        } catch (ActivityNotFoundException e) {
            Toast.makeText(activity, "No app on this phone can share it.", Toast.LENGTH_LONG).show();
        }
    }

    static String clean(String name) {
        String n = name == null ? "" : name.replaceAll("[^A-Za-z0-9._-]", "");
        if (n.length() == 0 || n.startsWith(".")) {
            n = "result.jpg";
        }
        return n.length() > 60 ? n.substring(n.length() - 60) : n;
    }

    File fetch(String url, String name) {
        HttpURLConnection c = null;
        try {
            File dir = freshDir();
            if (dir == null) {
                return null;
            }
            c = (HttpURLConnection) new URL(url).openConnection();
            c.setConnectTimeout(20000);
            c.setReadTimeout(60000);
            String cookie = CookieManager.getInstance().getCookie(MainActivity.START);
            if (cookie != null) {
                c.setRequestProperty("Cookie", cookie);
            }
            c.setRequestProperty("User-Agent", MainActivity.agent);
            if (c.getResponseCode() != 200) {
                return null;
            }
            File out = new File(dir, name);
            InputStream in = c.getInputStream();
            OutputStream os = new FileOutputStream(out);
            try {
                byte[] buf = new byte[16384];
                int n;
                long total = 0;
                while ((n = in.read(buf)) > 0) {
                    total += n;
                    if (total > 15L * 1024 * 1024) {
                        return null; // a result sheet is far smaller
                    }
                    os.write(buf, 0, n);
                }
            } finally {
                os.close();
                in.close();
            }
            byte[] head = new byte[4];
            java.io.FileInputStream check = new java.io.FileInputStream(out);
            int got;
            try {
                got = check.read(head);
            } finally {
                check.close();
            }
            if (got < 4 || !looksRight(head, name.endsWith(".pdf") ? "application/pdf" : "image/jpeg")) {
                return null; // R80: a web page instead of the file is never shared
            }
            return out;
        } catch (Exception e) {
            return null;
        } finally {
            if (c != null) {
                c.disconnect();
            }
        }
    }
}
