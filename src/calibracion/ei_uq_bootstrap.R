#!/usr/bin/env Rscript
# FASE 4 · UQ de la matriz por BOOTSTRAP de municipios (Romero et al., espíritu)
# =============================================================================
# Remuestrea municipios con reemplazo B veces, re-estima la matriz (lphom, liviano)
# y devuelve media/sd/percentiles por celda → banda de incertidumbre de la matriz.
#
# Uso: Rscript ei_uq_bootstrap.R <r1.csv> <r2.csv> <out_prefix> <B> <metodo>

suppressMessages(library(lphom))
a <- commandArgs(trailingOnly = TRUE)
m1 <- as.matrix(read.csv(a[1], check.names = FALSE))
m2 <- as.matrix(read.csv(a[2], check.names = FALSE))
pref <- a[3]; B <- as.integer(a[4]); metodo <- if (length(a) >= 5) a[5] else "lphom"
fn <- switch(metodo, nslphom = nslphom, tslphom = tslphom, lphom = lphom)
set.seed(20260608)

n <- nrow(m1); R <- ncol(m1); C <- ncol(m2)
celdas <- array(NA_real_, dim = c(B, R, C))
for (b in seq_len(B)) {
  idx <- sample.int(n, n, replace = TRUE)
  out <- tryCatch(fn(m1[idx, ], m2[idx, ], new_and_exit_voters = "raw"),
                  error = function(e) NULL)
  if (is.null(out)) next
  celdas[b, , ] <- out$VTM[seq_len(R), seq_len(C)]
}
media <- apply(celdas, c(2, 3), mean, na.rm = TRUE)
sd_   <- apply(celdas, c(2, 3), sd,   na.rm = TRUE)
q025  <- apply(celdas, c(2, 3), quantile, 0.025, na.rm = TRUE)
q975  <- apply(celdas, c(2, 3), quantile, 0.975, na.rm = TRUE)
dn <- list(colnames(m1), colnames(m2))
for (nm in c("media", "sd_", "q025", "q975")) {
  x <- get(nm); dimnames(x) <- dn
  write.csv(round(as.data.frame(x), 4),
            paste0(pref, "_", sub("_$", "", nm), ".csv"), row.names = TRUE)
}
cat(sprintf("UQ bootstrap OK | B=%d | metodo=%s | sd media celdas=%.2f%% | sd máx=%.2f%%\n",
            B, metodo, mean(sd_, na.rm = TRUE), max(sd_, na.rm = TRUE)))
