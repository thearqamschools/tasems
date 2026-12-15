package pk.thearqam.staff;

import android.app.Notification;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.app.job.JobInfo;
import android.app.job.JobParameters;
import android.app.job.JobScheduler;
import android.app.job.JobService;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.os.Build;
import android.webkit.CookieManager;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;

/**
 * R74 (project lead, 15 Dec 2026): every 15 minutes, even with the app closed, asks TASEMS for new notices (e.g. "Substitute
 * lecture today") and shows each once as a phone notification. Uses the phone's own job scheduler (no Firebase or Google
 * account, the lead's choice); Android may run it a little later when the phone is saving battery.
 */
public class NoticeJob extends JobService {
    static final int JOB_ID = 74;
    static final String CHANNEL = "substitutes";
    static final long EVERY = 15L * 60L * 1000L;

    /** Starts the 15-minute check once; it stays after a restart of the phone. */
    static void schedule(Context c) {
        JobScheduler js = (JobScheduler) c.getSystemService(Context.JOB_SCHEDULER_SERVICE);
        if (js == null) {
            return;
        }
        for (JobInfo j : js.getAllPendingJobs()) {
            if (j.getId() == JOB_ID) {
                return;
            }
        }
        JobInfo info = new JobInfo.Builder(JOB_ID, new ComponentName(c, NoticeJob.class))
                .setPeriodic(EVERY)
                .setRequiredNetworkType(JobInfo.NETWORK_TYPE_ANY)
                .setPersisted(true)
                .build();
        js.schedule(info);
    }

    @Override
    public boolean onStartJob(final JobParameters params) {
        final Context c = getApplicationContext();
        new Thread(new Runnable() {
            @Override
            public void run() {
                try {
                    check(c);
                } catch (Exception e) {
                    // no internet, signed out, or TASEMS not reachable: try again next time
                }
                jobFinished(params, false);
            }
        }).start();
        return true;
    }

    @Override
    public boolean onStopJob(JobParameters params) {
        return true;
    }

    static void check(Context c) throws Exception {
        String cookie = CookieManager.getInstance().getCookie(MainActivity.START);
        if (cookie == null || cookie.isEmpty()) {
            return; // not signed in
        }
        HttpURLConnection con = (HttpURLConnection) new URL(MainActivity.START + "notices/new/").openConnection();
        con.setConnectTimeout(15000);
        con.setReadTimeout(15000);
        con.setInstanceFollowRedirects(false);
        con.setRequestProperty("Cookie", cookie);
        con.setRequestProperty("Accept", "application/json");
        try {
            if (con.getResponseCode() != 200) {
                return;
            }
            InputStream in = con.getInputStream();
            ByteArrayOutputStream out = new ByteArrayOutputStream();
            byte[] buf = new byte[4096];
            int n;
            while ((n = in.read(buf)) > 0) {
                out.write(buf, 0, n);
            }
            in.close();
            JSONArray list = new JSONObject(out.toString("UTF-8")).optJSONArray("notices");
            for (int i = 0; list != null && i < list.length(); i++) {
                JSONObject item = list.getJSONObject(i);
                show(c, item.optInt("id"), item.optString("title"), item.optString("body"));
            }
        } finally {
            con.disconnect();
        }
    }

    static void show(Context c, int id, String title, String body) throws Exception {
        NotificationManager nm = (NotificationManager) c.getSystemService(Context.NOTIFICATION_SERVICE);
        if (nm == null) {
            return;
        }
        Notification.Builder b;
        if (Build.VERSION.SDK_INT >= 26) {
            // Android 8 and later need a channel; built by name so the app still builds against Android 6.
            Class<?> nc = Class.forName("android.app.NotificationChannel");
            Object channel = nc.getConstructor(String.class, CharSequence.class, int.class)
                    .newInstance(CHANNEL, "Substitute lectures", 4 /* IMPORTANCE_HIGH */);
            nm.getClass().getMethod("createNotificationChannel", nc).invoke(nm, channel);
            b = Notification.Builder.class.getConstructor(Context.class, String.class).newInstance(c, CHANNEL);
        } else {
            b = new Notification.Builder(c);
            b.setPriority(Notification.PRIORITY_HIGH);
            b.setDefaults(Notification.DEFAULT_ALL);
        }
        Intent open = new Intent(c, MainActivity.class);
        open.setFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP);
        open.putExtra("open", MainActivity.START);
        int flags = PendingIntent.FLAG_UPDATE_CURRENT | 0x04000000; // FLAG_IMMUTABLE (needed from Android 12)
        b.setSmallIcon(R.drawable.ic_notify)
                .setContentTitle(title)
                .setContentText(body)
                .setStyle(new Notification.BigTextStyle().bigText(body))
                .setAutoCancel(true)
                .setColor(0xFF3E4095)
                .setContentIntent(PendingIntent.getActivity(c, id, open, flags));
        nm.notify(id, b.build());
    }
}
