package com.gazire.gitatas;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.app.Service;
import android.content.Context;
import android.content.Intent;
import android.content.pm.ServiceInfo;
import android.net.wifi.WifiManager;
import android.os.Build;
import android.os.IBinder;
import android.os.PowerManager;

/** Fica no ar enquanto a pessoa grava: o Android deixa o microfone aberto,
 *  o processador acordado e o Wi-Fi ligado com a tela apagada. */
public class GravacaoService extends Service {
    private PowerManager.WakeLock acordado;
    private WifiManager.WifiLock rede;

    @Override
    public int onStartCommand(Intent intent, int flags, int startId) {
        NotificationManager nm = (NotificationManager) getSystemService(NOTIFICATION_SERVICE);
        nm.createNotificationChannel(new NotificationChannel("gravacao", "gitAtas",
                NotificationManager.IMPORTANCE_LOW));
        PendingIntent abrir = PendingIntent.getActivity(this, 0,
                new Intent(this, MainActivity.class).addFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP),
                PendingIntent.FLAG_IMMUTABLE);
        Notification aviso = new Notification.Builder(this, "gravacao")
                .setSmallIcon(getApplicationInfo().icon)
                .setContentTitle("gitAtas")
                .setContentText("Recording the meeting / Gravando a reuniao")
                .setContentIntent(abrir)
                .setOngoing(true)
                .build();
        if (Build.VERSION.SDK_INT >= 30) {
            startForeground(1, aviso, ServiceInfo.FOREGROUND_SERVICE_TYPE_MICROPHONE);
        } else {
            startForeground(1, aviso);
        }
        if (acordado == null) {
            PowerManager pm = (PowerManager) getSystemService(Context.POWER_SERVICE);
            acordado = pm.newWakeLock(PowerManager.PARTIAL_WAKE_LOCK, "gitatas:gravacao");
            // teto de seguranca: nenhuma reuniao segura a bateria por mais que isto
            acordado.acquire(8 * 60 * 60 * 1000L);
            WifiManager wm = (WifiManager) getApplicationContext()
                    .getSystemService(Context.WIFI_SERVICE);
            rede = wm.createWifiLock(WifiManager.WIFI_MODE_FULL_HIGH_PERF, "gitatas:gravacao");
            rede.acquire();
        }
        return START_NOT_STICKY;
    }

    @Override
    public void onDestroy() {
        if (acordado != null && acordado.isHeld()) acordado.release();
        if (rede != null && rede.isHeld()) rede.release();
        super.onDestroy();
    }

    @Override
    public IBinder onBind(Intent intent) {
        return null;
    }
}
