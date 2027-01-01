package com.gazire.gitatas;

/** Prova das regras do certificado. Rodada por testes/test_apk.py. */
public class ConfiancaProva {
    private static void igual(Object esperado, Object obtido) {
        if (!String.valueOf(esperado).equals(String.valueOf(obtido)))
            throw new AssertionError("esperado " + esperado + ", veio " + obtido);
    }

    public static void main(String[] args) {
        String pc = "https://192.168.0.5:8765/p/x";
        String api = "https://192.168.0.5:8765/api/who/x";
        igual(Confianca.PERGUNTAR, Confianca.decidir(null, "AA", api, pc));
        igual(Confianca.ACEITAR, Confianca.decidir("AA", "AA", api, pc));
        igual(Confianca.MUDOU, Confianca.decidir("AA", "BB", api, pc));
        igual(Confianca.RECUSAR, Confianca.decidir("AA", "AA", "https://outro.site/x", pc));
        igual(Confianca.RECUSAR, Confianca.decidir("AA", "AA", "https://192.168.0.5:9999/", pc));
        igual(null, Confianca.autoridade("http://192.168.0.5/"));
        igual("BA:78", Confianca.impressao("abc".getBytes()).substring(0, 5));
    }
}
