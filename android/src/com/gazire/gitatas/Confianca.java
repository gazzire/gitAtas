package com.gazire.gitatas;

import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;

/** Decide o que fazer com o certificado proprio do computador da reuniao.
 *  Sem nada de Android, para dar para testar no computador. */
final class Confianca {
    static final int ACEITAR = 0, PERGUNTAR = 1, MUDOU = 2, RECUSAR = 3;

    private Confianca() {}

    /** SHA-256 do certificado, em pares hexadecimais separados por dois pontos. */
    static String impressao(byte[] certificado) {
        try {
            StringBuilder s = new StringBuilder();
            for (byte b : MessageDigest.getInstance("SHA-256").digest(certificado)) {
                if (s.length() > 0) s.append(':');
                s.append(String.format("%02X", b & 0xff));
            }
            return s.toString();
        } catch (NoSuchAlgorithmException e) {
            throw new IllegalStateException(e);
        }
    }

    /** Endereco e porta de uma URL https, ou null se nao for https. */
    static String autoridade(String url) {
        try {
            java.net.URI u = new java.net.URI(url);
            if (!"https".equalsIgnoreCase(u.getScheme()) || u.getHost() == null) return null;
            return u.getHost().toLowerCase() + ":" + (u.getPort() < 0 ? 443 : u.getPort());
        } catch (java.net.URISyntaxException e) {
            return null;
        }
    }

    /** guardada: impressao ja aceita para este endereco, ou null na primeira vez. */
    static int decidir(String guardada, String atual, String urlDoErro, String urlDaReuniao) {
        String erro = autoridade(urlDoErro);
        if (erro == null || !erro.equals(autoridade(urlDaReuniao))) return RECUSAR;
        if (guardada == null) return PERGUNTAR;
        return guardada.equals(atual) ? ACEITAR : MUDOU;
    }
}
