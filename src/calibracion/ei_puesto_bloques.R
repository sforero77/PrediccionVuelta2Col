#!/usr/bin/env Rscript
# FASE 4 · EI a nivel PUESTO por BLOQUES (departamento) — esquiva el O(n²) de memoria
# ==================================================================================
# La familia lphom escala como O(unidades²) en RAM: ~13k puestos pide ~47 GB.
# Solución: estimar por departamento (cada uno ~400-2000 puestos, cabe en RAM),
# acumular las transferencias en votos y normalizar a una matriz NACIONAL. Bonus:
# quedan matrices por departamento (heterogeneidad regional).
#
# Uso: Rscript ei_puesto_bloques.R <r1.csv> <r2.csv> <dept.csv> <out_prefix> <metodo>
#   r1/r2: matrices puesto×opción (mismas columnas/orden, mismas filas/orden)
#   dept : 1 columna 'dep' con el código de departamento por puesto (mismo orden)

suppressMessages(library(lphom))
a <- commandArgs(trailingOnly = TRUE)
m1 <- as.matrix(read.csv(a[1], check.names = FALSE))
m2 <- as.matrix(read.csv(a[2], check.names = FALSE))
dep <- read.csv(a[3], colClasses = "character")[[1]]
pref <- a[4]; metodo <- if (length(a) >= 5) a[5] else "tslphom"
fn <- switch(metodo, nslphom = nslphom, tslphom = tslphom, lphom = lphom)

deps <- sort(unique(dep))
nat_votes <- matrix(0, ncol(m1), ncol(m2), dimnames = list(colnames(m1), colnames(m2)))
diag_rows <- list()
for (dd in deps) {
  idx <- which(dep == dd)
  if (length(idx) < 5) next                       # depto sin suficientes puestos
  x1 <- m1[idx, , drop = FALSE]; x2 <- m2[idx, , drop = FALSE]
  x1 <- x1[, colSums(x1) > 0, drop = FALSE]        # quitar opciones vacías en el depto
  x2 <- x2[, colSums(x2) > 0, drop = FALSE]
  out <- tryCatch(fn(x1, x2, new_and_exit_voters = "raw"), error = function(e) NULL)
  if (is.null(out)) { cat("  depto", dd, "FALLÓ\n"); next }
  vv <- out$VTM.votes[seq_len(ncol(x1)), seq_len(ncol(x2)), drop = FALSE]
  # acumular en la matriz nacional (alineando por nombre de opción)
  nat_votes[rownames(vv), colnames(vv)] <- nat_votes[rownames(vv), colnames(vv)] + vv
  diag_rows[[dd]] <- data.frame(dep = dd, puestos = length(idx),
                                HETe = round(out$HETe, 3))
}
vtm <- prop.table(nat_votes, 1) * 100
vtm[is.na(vtm)] <- 0
write.csv(round(vtm, 4), paste0(pref, "_vtm.csv"), row.names = TRUE)
write.csv(do.call(rbind, diag_rows), paste0(pref, "_diag_dep.csv"), row.names = FALSE)
cat(sprintf("PUESTO/bloques OK | %s | deptos=%d | HETe medio=%.2f\n",
            metodo, length(diag_rows), mean(sapply(diag_rows, function(x) x$HETe))))
