package com.gazire.gitatas;

import android.Manifest;
import android.app.Activity;
import android.app.AlertDialog;
import android.content.DialogInterface;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.PackageManager;
import android.net.Uri;
import android.net.http.SslCertificate;
import android.net.http.SslError;
import android.os.Build;
import android.os.Bundle;
import android.view.View;
import android.webkit.SslErrorHandler;
import android.webkit.JavascriptInterface;
import android.webkit.PermissionRequest;
import android.webkit.WebChromeClient;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.TextView;
import android.widget.Toast;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

/** gitAtas Android: cada celular um microfone.
 *  Abre o gravador do computador da reuniao, identificado pelo QR pessoal.
 *  Link do QR: gitatas://abrir?url=https://computador:8765/p/TOKEN
 *  ou digite o endereco do computador na primeira tela. */
public class MainActivity extends Activity {
    private WebView web;
    private String reuniao;
    private boolean gravando;
    // pedidos que chegam enquanto a pergunta do certificado esta na tela
    private final List<SslErrorHandler> esperando = new ArrayList<SslErrorHandler>();

    @Override
    protected void onCreate(Bundle saved) {
        super.onCreate(saved);
        if (checkSelfPermission(Manifest.permission.RECORD_AUDIO)
                != PackageManager.PERMISSION_GRANTED) {
            requestPermissions(new String[]{
                    Manifest.permission.RECORD_AUDIO,
                    Manifest.permission.CAMERA}, 1);
        } else if (Build.VERSION.SDK_INT >= 33
                && checkSelfPermission("android.permission.POST_NOTIFICATIONS")
                != PackageManager.PERMISSION_GRANTED) {
            requestPermissions(new String[]{"android.permission.POST_NOTIFICATIONS"}, 2);
        }
        String url = null;
        Uri data = getIntent() != null ? getIntent().getData() : null;
        if (data != null && data.getQueryParameter("url") != null) {
            url = data.getQueryParameter("url");
        }
        SharedPreferences prefs = getSharedPreferences("gitatas", MODE_PRIVATE);
        if (url == null) url = prefs.getString("url", null);
        if (url != null && !url.isEmpty()) {
            openRecorder(url);
        } else {
            showEntry(prefs);
        }
    }

    private void showEntry(final SharedPreferences prefs) {
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(48, 96, 48, 48);
        TextView title = new TextView(this);
        title.setText("gitAtas");
        title.setTextSize(40);
        root.addView(title);
        TextView sub = new TextView(this);
        sub.setText("Every phone is a microphone.\nScan your personal QR, or paste the meeting link.");
        sub.setTextSize(17);
        root.addView(sub);
        final EditText input = new EditText(this);
        input.setHint("https://computer:8765/p/your-token");
        root.addView(input);
        Button go = new Button(this);
        go.setText("OPEN RECORDER");
        go.setTextSize(20);
        go.setOnClickListener(new View.OnClickListener() {
            @Override public void onClick(View v) {
                String url = input.getText().toString().trim();
                if (!url.isEmpty()) {
                    prefs.edit().putString("url", url).apply();
                    openRecorder(url);
                }
            }
        });
        root.addView(go);
        setContentView(root);
    }

    private void openRecorder(String url) {
        web = new WebView(this);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        web.addJavascriptInterface(new Ponte(), "gitAtasApp");
        // com a tela apagada a pagina continua com prioridade
        web.setRendererPriorityPolicy(WebView.RENDERER_PRIORITY_IMPORTANT, false);
        reuniao = url;
        web.setWebViewClient(new WebViewClient() {
            @Override
            public void onReceivedSslError(WebView view, SslErrorHandler handler, SslError error) {
                conferirCertificado(handler, error);
            }
        });
        web.setWebChromeClient(new WebChromeClient() {
            @Override
            public void onPermissionRequest(final PermissionRequest request) {
                runOnUiThread(new Runnable() {
                    @Override public void run() {
                        request.grant(request.getResources());
                    }
                });
            }
        });
        setContentView(web);
        web.loadUrl(url);
    }

    /** O computador usa certificado proprio. Aceita so o que a pessoa confirmou,
     *  so no endereco da reuniao, e avisa se ele mudar. */
    private void conferirCertificado(SslErrorHandler handler, SslError error) {
        Bundle estado = SslCertificate.saveState(error.getCertificate());
        byte[] der = estado == null ? null : estado.getByteArray("x509-certificate");
        final String endereco = Confianca.autoridade(reuniao);
        if (der == null || endereco == null) {
            handler.cancel();
            return;
        }
        final SharedPreferences prefs = getSharedPreferences("gitatas", MODE_PRIVATE);
        final String atual = Confianca.impressao(der);
        int decisao = Confianca.decidir(prefs.getString("cert:" + endereco, null), atual,
                error.getUrl(), reuniao);
        if (decisao == Confianca.ACEITAR) {
            handler.proceed();
            return;
        }
        if (decisao == Confianca.RECUSAR) {
            handler.cancel();
            return;
        }
        esperando.add(handler);
        if (esperando.size() > 1) return;
        String aviso = decisao == Confianca.MUDOU
                ? t("WARNING: the certificate of this computer changed.\n\n",
                    "ATENCAO: o certificado deste computador mudou.\n\n")
                : "";
        new AlertDialog.Builder(this)
                .setTitle(t("Trust the meeting computer?", "Confiar no computador da reuniao?"))
                .setMessage(aviso + endereco + "\n\n"
                        + t("Only accept if this is the computer of your meeting.",
                            "So aceite se este for o computador da sua reuniao.")
                        + "\n\nSHA-256: " + atual)
                .setCancelable(false)
                .setPositiveButton(t("Trust", "Confiar"), new DialogInterface.OnClickListener() {
                    @Override public void onClick(DialogInterface d, int w) {
                        prefs.edit().putString("cert:" + endereco, atual).apply();
                        for (SslErrorHandler h : esperando) h.proceed();
                        esperando.clear();
                    }
                })
                .setNegativeButton(t("Cancel", "Cancelar"), new DialogInterface.OnClickListener() {
                    @Override public void onClick(DialogInterface d, int w) {
                        for (SslErrorHandler h : esperando) h.cancel();
                        esperando.clear();
                        Toast.makeText(MainActivity.this, t("Connection refused.",
                                "Conexao recusada."), Toast.LENGTH_LONG).show();
                    }
                })
                .show();
    }

    /** A pagina do gravador avisa quando comeca e quando para. */
    private class Ponte {
        @JavascriptInterface
        public void gravando(boolean ligado) {
            gravando = ligado;
            Intent servico = new Intent(MainActivity.this, GravacaoService.class);
            if (!ligado) {
                stopService(servico);
            } else if (checkSelfPermission(Manifest.permission.RECORD_AUDIO)
                    == PackageManager.PERMISSION_GRANTED) {
                startForegroundService(servico);
            }
        }
    }

    @Override
    protected void onDestroy() {
        stopService(new Intent(this, GravacaoService.class));
        super.onDestroy();
    }

    private static String t(String en, String pt) {
        return "pt".equals(Locale.getDefault().getLanguage()) ? pt : en;
    }

    @Override
    public void onBackPressed() {
        // gravando, o botao voltar so esconde o aplicativo
        if (gravando) moveTaskToBack(true);
        else if (web != null && web.canGoBack()) web.goBack();
        else super.onBackPressed();
    }
}
