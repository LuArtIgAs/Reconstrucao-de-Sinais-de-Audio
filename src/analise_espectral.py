import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.signal import spectrogram

from .extracao_audio import SinalReconstruido
from .imagem import ManipuladorImagem


class AnalisadorAudio:
    """Gera imagens intermediárias do pipeline, métricas quantitativas e análises espectrais."""

    # Janelas aproximadas da sístole (entre fim de S1 e início de S2) em segundos relativos ao gráfico
    JANELA_SISTOLE_S = {
        "normal": (0.160, 0.355),
        "still": (0.165, 0.345),
        "vsd": (0.115, 0.355),
    }

    CORES_SINAIS = {
        "normal": "#1d4ed8",
        "still": "#0f766e",
        "vsd": "#b91c1c",
    }

    @staticmethod
    def _espectro_fft(sinal, fs):
        n = len(sinal)
        if n == 0:
            return np.array([], dtype=np.float64), np.array([], dtype=np.float64)
        janela = np.hanning(n)
        soma_j = float(np.sum(janela))
        freqs = np.fft.rfftfreq(n, d=1.0 / fs)
        if soma_j <= 0.0:
            return freqs, np.zeros_like(freqs)
        espectro = np.abs(np.fft.rfft(sinal * janela)) * (2.0 / soma_j)
        # Bins DC (k=0) e Nyquist (quando n é par) não têm par conjugado -> metade do ganho
        espectro[0] *= 0.5
        if n % 2 == 0:
            espectro[-1] *= 0.5
        return freqs, espectro

    @staticmethod
    def _contar_cruzamentos_zero(sinal):
        """Conta trocas reais de sinal ignorando amostras exatamente iguais a zero."""
        nao_zero = np.asarray(sinal, dtype=np.float64)
        nao_zero = nao_zero[nao_zero != 0.0]
        if len(nao_zero) < 2:
            return 0
        return int(np.sum(np.diff(np.signbit(nao_zero))))

    @staticmethod
    def _freq_pico(freqs, mag, f_min):
        if len(freqs) == 0:
            return 0.0
        valid = freqs >= f_min
        if not np.any(valid) or float(np.max(mag[valid])) <= 1e-12:
            return 0.0
        return float(freqs[valid][int(np.argmax(mag[valid]))])

    def calcular_metricas(self, resultado: SinalReconstruido):
        """Calcula métricas temporais e espectrais (ciclo completo e janela sistólica)."""
        nome = resultado.roi.nome
        fs = resultado.fs
        sinal = resultado.sinal_5khz_fisico
        freqs, mag = self._espectro_fft(sinal, fs)
        energia = mag**2
        e_total = float(np.sum(energia)) + 1e-12

        def fracao_banda(f_arr, e_arr, f_min, f_max, total):
            if len(f_arr) == 0:
                return 0.0
            mask = (f_arr >= f_min) & (f_arr < f_max)
            return float(np.sum(e_arr[mask]) / total * 100.0)

        # Sístole isolada (onde ocorrem o silêncio Normal, o sopro de Still e o sopro VSD)
        t0, t1 = self.JANELA_SISTOLE_S.get(nome, (0.0, resultado.roi.duracao_s))
        i0 = max(0, min(int(round(t0 * fs)), len(sinal)))
        i1 = max(i0, min(int(round(t1 * fs)), len(sinal)))
        seg_sis = sinal[i0:i1]
        dur_sis = len(seg_sis) / float(fs)
        f_sis, m_sis = self._espectro_fft(seg_sis, fs)
        e_sis = m_sis**2
        e_sis_tot = float(np.sum(e_sis)) + 1e-12

        pico_freq = self._freq_pico(freqs, mag, 30.0)
        centroide_espectral = float(np.sum(freqs * energia) / e_total) if len(freqs) else 0.0

        pico_sis = self._freq_pico(f_sis, m_sis, 40.0)
        centroide_sis = float(np.sum(f_sis * e_sis) / e_sis_tot) if len(f_sis) else 0.0

        # Taxa de cruzamentos por zero (ZCR) em Hz
        dur_ciclo = max(float(resultado.roi.duracao_s), 1e-12)
        zcr = float(self._contar_cruzamentos_zero(sinal) / (2.0 * dur_ciclo))
        zcr_sis = float(self._contar_cruzamentos_zero(seg_sis) / (2.0 * dur_sis)) if dur_sis > 0.0 else 0.0
        rms_sis = float(np.sqrt(np.mean(seg_sis**2)) * 100.0) if len(seg_sis) > 0 else 0.0

        return {
            "nome": nome,
            "rotulo": resultado.roi.rotulo,
            "intervalo_tempo_s": [resultado.roi.t_inicio, resultado.roi.t_fim],
            "duracao_s": round(resultado.roi.duracao_s, 4),
            "largura_plot_px": int(resultado.roi.roi_plot.shape[1]),
            "altura_plot_px": int(resultado.roi.roi_plot.shape[0]),
            "n_intervalos_grade": int(resultado.roi.n_intervalos_tempo),
            "dx_grade_px": round(resultado.roi.dx_grade, 2),
            "y_zero_px": round(resultado.roi.y_zero, 2),
            "px_por_100pct": round(resultado.roi.px_por_100pct, 2),
            "pixels_curva": int(resultado.roi.mascara_curva.sum()),
            "pixels_textos_removidos": int(resultado.roi.mascara_textos_removidos.sum()),
            "colunas_interpoladas": [int(c) for c in resultado.colunas_interpoladas],
            "taxa_aderencia_mascara_pct": round(resultado.taxa_aderencia_mascara * 100.0, 2),
            "fs_hz": int(fs),
            "n_amostras_wav": int(len(resultado.pcm_int16)),
            "amplitude_min_pct": round(float(resultado.sinal_percentual.min() * 100.0), 2),
            "amplitude_max_pct": round(float(resultado.sinal_percentual.max() * 100.0), 2),
            "rms_ciclo_pct": round(float(np.sqrt(np.mean(sinal**2)) * 100.0), 2),
            "rms_sistole_pct": round(rms_sis, 2),
            "zcr_ciclo_hz": round(zcr, 1),
            "zcr_sistole_hz": round(zcr_sis, 1),
            "freq_pico_ciclo_hz": round(pico_freq, 1),
            "centroide_espectral_ciclo_hz": round(centroide_espectral, 1),
            "energia_ciclo_10_80hz_pct": round(fracao_banda(freqs, energia, 10.0, 80.0, e_total), 2),
            "energia_ciclo_90_170hz_pct": round(fracao_banda(freqs, energia, 90.0, 170.0, e_total), 2),
            "energia_ciclo_170_500hz_pct": round(fracao_banda(freqs, energia, 170.0, 500.0, e_total), 2),
            "janela_sistole_s": [t0, t1],
            "freq_pico_sistole_hz": round(pico_sis, 1),
            "centroide_espectral_sistole_hz": round(centroide_sis, 1),
            "energia_sistole_10_80hz_pct": round(fracao_banda(f_sis, e_sis, 10.0, 80.0, e_sis_tot), 2),
            "energia_sistole_90_170hz_pct": round(fracao_banda(f_sis, e_sis, 90.0, 170.0, e_sis_tot), 2),
            "energia_sistole_170_500hz_pct": round(fracao_banda(f_sis, e_sis, 170.0, 500.0, e_sis_tot), 2),
            "pcm_min": int(resultado.pcm_int16.min()),
            "pcm_max": int(resultado.pcm_int16.max()),
            "dc_offset_pcm": round(float(np.mean(resultado.pcm_int16)), 4),
        }

    def salvar_intermediarias(self, resultado: SinalReconstruido, dir_saida):
        """Salva todas as imagens intermediárias de um sinal em subpasta dedicada."""
        roi = resultado.roi
        pasta = Path(dir_saida) / "intermediarias" / roi.nome
        pasta.mkdir(parents=True, exist_ok=True)

        # Etapa 1: ROI original do painel e área útil do gráfico
        ManipuladorImagem.salvar(roi.roi_painel, pasta / "01_roi_painel.png", modo="clip")
        ManipuladorImagem.salvar(roi.roi_plot, pasta / "02_roi_plot.png", modo="clip")

        # Etapa 2a: Remoção de grade e eixos por proeminência azul (textos azuis ainda visíveis)
        ManipuladorImagem.salvar(roi.mapa_azul, pasta / "03_sem_grid_eixos.png", modo="abs_norm")

        # Etapa 2b: Diagnóstico visual da remoção de textos (curva em azul, textos removidos em vermelho)
        diag_rgb = np.full_like(roi.roi_plot, 255, dtype=np.uint8)
        diag_rgb[roi.mascara_curva] = [25, 65, 210]
        diag_rgb[roi.mascara_textos_removidos] = [220, 38, 38]
        ManipuladorImagem.salvar(diag_rgb, pasta / "04_mascara_curva_vs_textos.png", modo="clip")

        # Etapa 2c: Mapa limpo da curva (sem grade, eixos nem rótulos)
        ManipuladorImagem.salvar(roi.mapa_curva_limpa, pasta / "05_curva_limpa.png", modo="abs_norm")

        # Etapa 3: Filtros espaciais do Requisito 1 sobre a curva limpa
        ManipuladorImagem.salvar(resultado.mapa_suavizado, pasta / "06_gaussiano_req1.png", modo="abs_norm")
        ManipuladorImagem.salvar(resultado.sobel_magnitude, pasta / "07_sobel_magnitude_req1.png", modo="abs_norm")
        ManipuladorImagem.salvar(resultado.laplaciano, pasta / "08_laplaciano_req1.png", modo="abs_norm")

        # Etapa 4: Sobreposição da curva 1D extraída sobre a ROI original + figura resumo do pipeline
        self._plotar_pipeline_sinal(resultado, pasta / "09_pipeline_completo.png")
        return pasta

    def _plotar_pipeline_sinal(self, res: SinalReconstruido, caminho):
        roi = res.roi
        fig, axes = plt.subplots(6, 1, figsize=(11, 13), constrained_layout=True)
        fig.suptitle(
            f"Pipeline Automatizado — {roi.rotulo} ({roi.t_inicio:.3f}–{roi.t_fim:.3f} s)",
            fontsize=13,
            fontweight="bold",
        )

        # 1. ROI recortada + grade detectada
        axes[0].imshow(roi.roi_plot)
        axes[0].axhline(roi.y_zero, color="lime", lw=0.8, ls="--", alpha=0.8, label="y = 0 detectado")
        axes[0].set_title("1. ROI segmentada automaticamente (com linha y = 0 calibrada)")
        axes[0].legend(loc="upper right", fontsize=8)
        axes[0].axis("off")

        # 2. Remoção de grade e eixos (proeminência azul)
        axes[1].imshow(roi.mapa_azul, cmap="magma")
        axes[1].set_title("2. Remoção de grade e eixos (proeminência azul — textos azuis ainda presentes)")
        axes[1].axis("off")

        # 3. Remoção de textos azuis (componentes conexos)
        diag_rgb = np.full_like(roi.roi_plot, 255, dtype=np.uint8)
        diag_rgb[roi.mascara_curva] = [25, 65, 210]
        diag_rgb[roi.mascara_textos_removidos] = [220, 38, 38]
        axes[2].imshow(diag_rgb)
        axes[2].set_title("3. Remoção de textos/rótulos por componentes conexos (azul = curva, vermelho = removido)")
        axes[2].axis("off")

        # 4. Filtragem espacial do Requisito 1 (Gaussiano + Sobel)
        axes[3].imshow(res.sobel_magnitude, cmap="inferno")
        axes[3].set_title("4. Filtragem espacial do Requisito 1 (Gaussiano 3×3 + Magnitude de Sobel)")
        axes[3].axis("off")

        # 5. Sobreposição da curva 1D extraída sobre a ROI original
        xs = np.arange(roi.roi_plot.shape[1])
        axes[4].imshow(roi.roi_plot)
        axes[4].plot(xs, res.y_extraido, color="#ef4444", lw=1.1, label="Curva 1D extraída")
        axes[4].set_title(
            f"5. Validação visual: sobreposição da curva extraída (aderência à máscara: {res.taxa_aderencia_mascara * 100:.1f}%)"
        )
        axes[4].legend(loc="upper right", fontsize=8)
        axes[4].axis("off")

        # 6. Sinal 1D reamostrado em 5000 Hz
        t_abs = roi.t_inicio + res.t_audio
        axes[5].plot(t_abs, res.sinal_5khz_fisico * 100.0, color=self.CORES_SINAIS.get(roi.nome, "#1d4ed8"), lw=1.0)
        axes[5].axhline(0.0, color="#64748b", lw=0.7, ls=":")
        axes[5].set_xlim(roi.t_inicio, roi.t_fim)
        axes[5].set_ylim(-100, 100)
        axes[5].set_xlabel("Tempo (s)")
        axes[5].set_ylabel("Amplitude (%)")
        axes[5].set_title(f"6. Sinal reconstruído e reamostrado ({res.fs} Hz, {len(res.pcm_int16)} amostras, 16 bits PCM)")
        axes[5].grid(True, alpha=0.3)

        fig.savefig(caminho, dpi=160)
        plt.close(fig)

    def salvar_visao_geral_segmentacao(self, imagem_rgb, resultados, caminho):
        """Mostra Figure1.png original com as 3 ROIs detectadas automaticamente destacadas."""
        fig, ax = plt.subplots(figsize=(7.5, 9.2), constrained_layout=True)
        ax.imshow(imagem_rgb)
        for res in resultados:
            y0, y1, x0, x1 = res.roi.bbox_plot
            cor = self.CORES_SINAIS.get(res.roi.nome, "#1d4ed8")
            rect = plt.Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, edgecolor=cor, lw=2.2)
            ax.add_patch(rect)
            ax.text(
                x0 + 6,
                y0 + 16,
                f"{res.roi.rotulo} [{x1 - x0 + 1}×{y1 - y0 + 1} px | {res.roi.duracao_s:.3f} s]",
                color="white",
                fontsize=8.5,
                fontweight="bold",
                bbox=dict(facecolor=cor, edgecolor="none", alpha=0.85, pad=2.5),
            )
        ax.set_title("Segmentação Automática das ROIs em Figure1.png (legenda inferior descartada)")
        ax.axis("off")
        Path(caminho).parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(caminho, dpi=160)
        plt.close(fig)

    def salvar_comparativo_formas_onda(self, resultados, caminho):
        """Gera comparativo das formas de onda reconstruídas em 5 kHz com janelas sistólicas."""
        fig, axes = plt.subplots(3, 1, figsize=(11, 7.5), sharex=True, constrained_layout=True)
        fig.suptitle("Comparativo das Formas de Onda Reconstruídas (fs = 5.000 Hz, 2.500 amostras)", fontsize=13, fontweight="bold")

        for ax, res in zip(axes, resultados):
            nome = res.roi.nome
            cor = self.CORES_SINAIS.get(nome, "#1d4ed8")
            t0, t1 = self.JANELA_SISTOLE_S.get(nome, (0.0, res.roi.duracao_s))
            ax.axvspan(t0, t1, color=cor, alpha=0.09, label=f"Janela sistólica ({t0:.3f}–{t1:.3f} s)")
            ax.plot(res.t_audio, res.sinal_5khz_fisico * 100.0, color=cor, lw=1.0)
            ax.axhline(0.0, color="#64748b", lw=0.7, ls=":")
            ax.set_ylim(-100, 100)
            ax.set_ylabel("Amplitude (%)")
            ax.set_title(
                f"{res.roi.rotulo} — Trecho original [{res.roi.t_inicio:.3f}, {res.roi.t_fim:.3f}] s | "
                f"Pico: [{res.sinal_percentual.min()*100:.1f}%, {res.sinal_percentual.max()*100:.1f}%]"
            )
            ax.grid(True, alpha=0.3)
            ax.legend(loc="upper right", fontsize=8.5)

        axes[-1].set_xlabel("Tempo relativo no trecho extraído (s)")
        axes[-1].set_xlim(0.0, max(r.roi.duracao_s for r in resultados))
        Path(caminho).parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(caminho, dpi=160)
        plt.close(fig)

    def salvar_analise_espectral(self, resultados, caminho_fft, caminho_spec):
        """Gera gráficos comparativos de FFT (ciclo completo e sístole) e espectrogramas STFT."""
        # 1. FFT comparativa (ciclo completo + janela sistólica)
        fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.8), constrained_layout=True)
        fig.suptitle("Análise Espectral (FFT) dos Sinais Reconstruídos (fs = 5.000 Hz)", fontsize=13, fontweight="bold")

        for ax in axes:
            ax.axvspan(90, 170, color="#0f766e", alpha=0.10, label="Faixa Still (90–170 Hz)")
            ax.axvspan(170, 500, color="#b91c1c", alpha=0.06, label="Faixa alta VSD (170–500 Hz)")

        for res in resultados:
            nome = res.roi.nome
            cor = self.CORES_SINAIS.get(nome, "#1d4ed8")
            f_full, m_full = self._espectro_fft(res.sinal_5khz_fisico, res.fs)
            axes[0].plot(f_full, m_full, color=cor, lw=1.4, label=res.roi.rotulo)

            t0, t1 = self.JANELA_SISTOLE_S.get(nome, (0.0, res.roi.duracao_s))
            i0 = max(0, min(int(round(t0 * res.fs)), len(res.sinal_5khz_fisico)))
            i1 = max(i0, min(int(round(t1 * res.fs)), len(res.sinal_5khz_fisico)))
            f_sis, m_sis = self._espectro_fft(res.sinal_5khz_fisico[i0:i1], res.fs)
            axes[1].plot(f_sis, m_sis, color=cor, lw=1.5, label=res.roi.rotulo)

        axes[0].set_title("Ciclo Cardíaco Completo (0,500 s)")
        axes[1].set_title("Apenas Sístole (entre S1 e S2)")
        for ax in axes:
            ax.set_xlim(0, 600)
            ax.set_xlabel("Frequência (Hz)")
            ax.set_ylabel("Magnitude espectral (escala física)")
            ax.grid(True, alpha=0.3)
            ax.legend(loc="upper right", fontsize=8.5)

        Path(caminho_fft).parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(caminho_fft, dpi=160)
        plt.close(fig)

        # 2. Espectrogramas STFT (análogos à Figura 2 do artigo de referência)
        fig, axes = plt.subplots(3, 1, figsize=(11, 8.2), sharex=True, constrained_layout=True)
        fig.suptitle("Espectrogramas (STFT) dos Áudios Reconstruídos (0–600 Hz)", fontsize=13, fontweight="bold")

        for ax, res in zip(axes, resultados):
            f_stft, t_stft, sxx = spectrogram(
                res.sinal_5khz_fisico,
                fs=res.fs,
                window="hann",
                nperseg=160,
                noverlap=144,
                nfft=512,
                mode="psd",
            )
            mask_f = f_stft <= 600.0
            sxx_db = 10.0 * np.log10(sxx[mask_f, :] + 1e-12)
            vmax = float(np.max(sxx_db))
            im = ax.pcolormesh(t_stft, f_stft[mask_f], sxx_db, shading="gouraud", cmap="turbo", vmin=vmax - 45.0, vmax=vmax)
            ax.axhline(90, color="white", lw=0.6, ls="--", alpha=0.6)
            ax.axhline(170, color="white", lw=0.6, ls="--", alpha=0.6)
            ax.set_ylabel("Freq. (Hz)")
            ax.set_title(f"{res.roi.rotulo} — Densidade espectral de potência (dB)")
            fig.colorbar(im, ax=ax, pad=0.01, label="dB")

        axes[-1].set_xlabel("Tempo relativo (s)")
        axes[-1].set_xlim(0.0, max(r.roi.duracao_s for r in resultados))
        Path(caminho_spec).parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(caminho_spec, dpi=160)
        plt.close(fig)

    def gerar_relatorio_artefatos(self, imagem_rgb, resultados, dir_saida):
        """Salva todas as figuras intermediárias, comparativos espectrais e métricas JSON."""
        base = Path(dir_saida)
        base.mkdir(parents=True, exist_ok=True)

        metricas = []
        for res in resultados:
            self.salvar_intermediarias(res, base)
            metricas.append(self.calcular_metricas(res))

        figuras = base / "figuras_relatorio"
        self.salvar_visao_geral_segmentacao(imagem_rgb, resultados, figuras / "01_segmentacao_rois.png")
        self.salvar_comparativo_formas_onda(resultados, figuras / "02_comparativo_formas_onda.png")
        self.salvar_analise_espectral(
            resultados,
            figuras / "03_comparativo_fft.png",
            figuras / "04_comparativo_espectrogramas.png",
        )

        caminho_json = base / "metricas_reconstrucao.json"
        caminho_json.write_text(json.dumps(metricas, indent=2, ensure_ascii=False), encoding="utf-8")
        return metricas, caminho_json
