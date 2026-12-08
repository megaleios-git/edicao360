"""Edição 360: etapas da edição de uma aula da série Jornada Bíblica 365.

Rodar sempre com o Python da Edição 360:  ~/.edicao-360/venv/bin/python edicao.py <etapa> <pasta de trabalho> ...

  transcrever <trab> <vídeo1> [vídeo2 ...]  transcreve cada vídeo (palavra a palavra) e guarda a lista em <trab>/videos.json
  aula <trab>                    com os cortes do plano.json, escreve <trab>/transcricao/aula.txt nos tempos da aula montada
  zooms <trab>                   calcula os zooms no rosto e grava no plano.json
  tabela <trab>                  escreve <trab>/tabela.md (cortes, versículos, cartões) para aprovação
  camadas <trab>                 renderiza os pergaminhos de versículo e os cartões laterais (só o que mudou)
  montar <trab> [ini fim]        monta o vídeo final (ou só um trecho de teste, em segundos da aula montada)
  quadros <trab> <arquivo> t1 t2 ...   folha de quadros (jpg) para conferir cortes e enquadramento

Tempos: "origem" = segundos dentro de cada arquivo; "aula" = segundos da aula já cortada e unida;
"final" = aula + duração da abertura.
"""
import hashlib, json, os, shutil, subprocess, sys

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MOTOR = f"{SKILL}/motor"
ABERTURA = f"{SKILL}/vinhetas/abertura.mp4"
ENCERRAMENTO = f"{SKILL}/vinhetas/encerramento.mp4"
ROSTO_PADRAO = [0.495, 0.38]
ZOOM_MAX_CARTAO = 1.25


def achar(prog):
    for c in (shutil.which(prog), f"/opt/homebrew/bin/{prog}", f"/usr/local/bin/{prog}"):
        if c and os.path.exists(c):
            return c
    sys.exit(f"Não achei o {prog}. Rode: bash {SKILL}/scripts/verificar.sh --instalar")


FF, FP = achar("ffmpeg"), achar("ffprobe")


def duracao(arq):
    return float(subprocess.check_output([FP, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", arq]).decode())


def ler(caminho):
    return json.load(open(caminho, encoding="utf-8"))


def gravar(caminho, dado):
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(dado, f, ensure_ascii=False, indent=1)


def mmss(t):
    t = max(0, t)
    return f"{int(t // 60):02d}:{int(t % 60):02d}"


def plano(trab):
    p = ler(f"{trab}/plano.json")
    p.setdefault("versos", [])
    p.setdefault("cartoes", [])
    p.setdefault("rosto", ROSTO_PADRAO)
    return p


def trechos(p):
    """Lista de (arquivo, ini_origem, fim_origem, ini_aula) na ordem da aula."""
    out, t = [], 0.0
    for v in p["videos"]:
        out.append((v["arquivo"], v["ini"], v["fim"], t))
        t += v["fim"] - v["ini"]
    return out, t


# ---------------------------------------------------------------- transcrever
def transcrever(trab, videos):
    import numpy
    from faster_whisper import WhisperModel

    os.makedirs(f"{trab}/transcricao", exist_ok=True)
    lista = []
    modelo = WhisperModel("small", device="cpu", compute_type="int8")
    for i, v in enumerate(videos, 1):
        v = os.path.abspath(v)
        base = f"{trab}/transcricao/{i:02d}"
        lista.append({"n": i, "arquivo": v, "duracao": round(duracao(v), 2)})
        if os.path.exists(base + ".json"):
            print(f"[{i}] já transcrito: {os.path.basename(v)}")
            continue
        print(f"[{i}] transcrevendo {os.path.basename(v)} ({lista[-1]['duracao'] / 60:.1f} min)...", flush=True)
        # o áudio vai decodificado pelo ffmpeg (16 kHz mono), sem depender do PyAV do faster-whisper
        bruto = subprocess.run([FF, "-v", "error", "-i", v, "-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                               check=True, capture_output=True).stdout
        audio = numpy.frombuffer(bruto, numpy.int16).astype(numpy.float32) / 32768.0
        segs, _ = modelo.transcribe(audio, language="pt", word_timestamps=True, vad_filter=False, beam_size=5)
        dados = []
        for s in segs:
            dados.append({"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip(),
                          "words": [{"w": w.word, "s": round(w.start, 2), "e": round(w.end, 2)} for w in (s.words or [])]})
        gravar(base + ".json", dados)
        with open(base + ".txt", "w", encoding="utf-8") as f:
            for s in dados:
                f.write(f"[{s['start']:8.2f}-{s['end']:8.2f}] {s['text']}\n")
    gravar(f"{trab}/videos.json", lista)
    print(f"ok: transcrições em {trab}/transcricao/ (NN.txt = tempos de origem de cada vídeo)")


# ---------------------------------------------------------------- aula
def palavras_aula(trab, p):
    """Palavras com o tempo da aula montada, só as que ficam dentro dos cortes."""
    vids = {v["arquivo"]: v["n"] for v in ler(f"{trab}/videos.json")}
    out = []
    for arq, ini, fim, base in trechos(p)[0]:
        for s in ler(f"{trab}/transcricao/{vids[arq]:02d}.json"):
            for w in s["words"]:
                if ini <= w["s"] < fim:
                    out.append((round(base + w["s"] - ini, 2), w["w"]))
    return out


def segmentos_aula(trab, p):
    vids = {v["arquivo"]: v["n"] for v in ler(f"{trab}/videos.json")}
    out = []
    for arq, ini, fim, base in trechos(p)[0]:
        for s in ler(f"{trab}/transcricao/{vids[arq]:02d}.json"):
            if ini <= s["start"] < fim:
                out.append((round(base + s["start"] - ini, 2), s["text"]))
    return out


def aula(trab):
    p = plano(trab)
    ab = duracao(ABERTURA)
    _, total = trechos(p)
    with open(f"{trab}/transcricao/aula.txt", "w", encoding="utf-8") as f:
        f.write(f"# tempos: [aula] (final = aula + {ab:.1f} s da abertura) | aula montada = {total / 60:.1f} min\n")
        linha, t0 = [], None
        for t, w in palavras_aula(trab, p):
            if t0 is None:
                t0 = t
            linha.append(f"{w.strip()}")
            if len(linha) >= 10 or w.strip().endswith((".", "?", "!")):
                f.write(f"[{t0:7.2f}] ({mmss(t0 + ab)}) {' '.join(linha)}\n")
                linha, t0 = [], None
        if linha:
            f.write(f"[{t0:7.2f}] ({mmss(t0 + ab)}) {' '.join(linha)}\n")
    # versão palavra a palavra, para sincronizar cartões
    with open(f"{trab}/transcricao/aula-palavras.txt", "w", encoding="utf-8") as f:
        for t, w in palavras_aula(trab, p):
            f.write(f"{t:.2f} {w.strip()}\n")
    print(f"ok: {trab}/transcricao/aula.txt e aula-palavras.txt ({total / 60:.1f} min de aula)")


# ---------------------------------------------------------------- zooms
def zooms(trab):
    """Troca o enquadramento (1.0 aberto, 1.25 médio, 1.5 fechado) em começos de frase, a cada 7 s ou mais.
    Plano aberto durante versículos (folga 1,5 s); no máximo 1.25 enquanto há cartão lateral."""
    p = plano(trab)
    _, total = trechos(p)
    versos, cartoes = p["versos"], p["cartoes"]

    def em_verso(t, folga=1.5):
        return any(v["ini"] - folga <= t <= v["fim"] + folga for v in versos)

    ciclo = [1.25, 1.0, 1.5, 1.0, 1.25, 1.5, 1.0]
    zs, ultimo, k, atual = [], -99.0, 0, 1.0
    for t, _ in segmentos_aula(trab, p):
        if t - ultimo < 7.0:
            continue
        novo = 1.0 if em_verso(t) else ciclo[k % len(ciclo)]
        if not em_verso(t):
            k += 1
        if novo > 1.0 and any(0 <= v["ini"] - t < 4.0 for v in versos):
            novo = 1.0
        if novo != atual:
            zs.append([round(max(0, t - 0.05), 3), novo])
            atual, ultimo = novo, t
    for v in versos:  # garante plano aberto 1 s antes de cada versículo
        a = v["ini"] - 1.0
        antes = 1.0
        for t, z in zs:
            if t <= a:
                antes = z
        if antes != 1.0:
            zs.append([round(a, 3), 1.0])
    zs.sort()
    zs = [[t, z] for t, z in zs if not (z != 1.0 and em_verso(t))]
    # limita durante os cartões
    pts = zs + [[total + 1, 1.0]]
    final = []
    for (a, z), (b, _) in zip(pts, pts[1:]):
        if z > ZOOM_MAX_CARTAO and any(a < c["fim"] + 0.5 and b > c["ini"] - 0.5 for c in cartoes):
            z = ZOOM_MAX_CARTAO
        final.append([a, z])
    p["zooms"] = final
    gravar(f"{trab}/plano.json", p)
    print(f"ok: {len(final)} trocas de enquadramento gravadas no plano.json")


# ---------------------------------------------------------------- tabela
def tabela(trab):
    p = plano(trab)
    ab = duracao(ABERTURA)
    _, total = trechos(p)
    L = [f"# Plano de edição: {os.path.basename(os.path.abspath(trab))}", "",
         f"Aula montada: {mmss(total)} · vídeo final com abertura e encerramento: {mmss(total + ab + duracao(ENCERRAMENTO))}.",
         "Tempos da tabela = tempo no vídeo final.", "", "## Cortes", "",
         "| Vídeo | Começa em | Termina em | Fica |", "|---|---|---|---|"]
    for v in p["videos"]:
        L.append(f"| {os.path.basename(v['arquivo'])} | {mmss(v['ini'])} | {mmss(v['fim'])} | {mmss(v['fim'] - v['ini'])} |")
    if p.get("notas_cortes"):
        L += ["", p["notas_cortes"]]
    L += ["", f"## Versículos ({len(p['versos'])})", "", "| # | Tempo | Referência | Texto (ACF) |", "|---|---|---|---|"]
    for i, v in enumerate(p["versos"], 1):
        L.append(f"| {i} | {mmss(v['ini'] + ab)} | {v['ref']} | {v['texto']} |")
    L += ["", f"## Cartões laterais ({len(p['cartoes'])})", "", "| # | Tempo | Quando ele diz | O que entra na lateral |", "|---|---|---|---|"]
    for i, c in enumerate(p["cartoes"], 1):
        itens = " · ".join(it["texto"] + (f" {it['sub']}" if it.get("sub") else "") for it in c["itens"])
        fim = f" → **{c['final']['texto']}**" if c.get("final") else ""
        L.append(f"| {i} | {mmss(c['ini'] + ab)} | {c.get('fala', '')} | **{c['titulo']}**: {itens}{fim} |")
    open(f"{trab}/tabela.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
    print(f"ok: {trab}/tabela.md")


# ---------------------------------------------------------------- camadas
def _render(comp, props, saida):
    props_arq = saida[:-5] + ".json"
    gravar(props_arq, props)
    # o Remotion grava rápido em ProRes 4444 (com transparência); o ffmpeg converte para WebM VP9 com alfa,
    # que fica com poucos KB, e o ProRes é apagado
    mov = saida[:-5] + ".mov"
    subprocess.run(["npx", "remotion", "render", "src/index.ts", comp, mov, f"--props={props_arq}", "--codec=prores",
                    "--prores-profile=4444", "--pixel-format=yuva444p10le", "--log=error"], cwd=MOTOR, check=True)
    subprocess.run([FF, "-v", "error", "-y", "-i", mov, "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-deadline", "realtime",
                    "-cpu-used", "8", "-row-mt", "1", "-b:v", "0", "-crf", "30", "-auto-alt-ref", "0", saida], check=True)
    os.remove(mov)


def _chave(d):
    return hashlib.sha1(json.dumps(d, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:10]


def camadas(trab):
    p = plano(trab)
    pasta = f"{trab}/camadas"
    os.makedirs(pasta, exist_ok=True)
    feitos = set()
    for i, v in enumerate(p["versos"]):
        props = {"texto": v["texto"], "referencia": v["ref"], "duracao": round(v["fim"] - v["ini"], 2)}
        arq = f"{pasta}/v{i:02d}-{_chave(props)}.webm"
        feitos.add(arq)
        if not os.path.exists(arq):
            print(f"versículo {i + 1}/{len(p['versos'])}: {v['ref']}", flush=True)
            _render("Versiculo", props, arq)
    for i, c in enumerate(p["cartoes"]):
        props = {k: c[k] for k in ("ini", "fim", "titulo", "tt", "itens", "final") if k in c}
        arq = f"{pasta}/c{i:02d}-{_chave(props)}.webm"
        feitos.add(arq)
        if not os.path.exists(arq):
            print(f"cartão {i + 1}/{len(p['cartoes'])}: {c['titulo']}", flush=True)
            _render("Cartao", props, arq)
    for a in os.listdir(pasta):  # tira camadas antigas que saíram do plano
        cam = f"{pasta}/{a}"
        if a.endswith(".webm") and cam not in feitos:
            os.remove(cam)
            os.path.exists(cam[:-5] + ".json") and os.remove(cam[:-5] + ".json")
    print(f"ok: {len(feitos)} camadas em {pasta}")


def lista_camadas(trab, p):
    out = []
    for i, v in enumerate(p["versos"]):
        props = {"texto": v["texto"], "referencia": v["ref"], "duracao": round(v["fim"] - v["ini"], 2)}
        out.append((v["ini"], v["fim"], f"{trab}/camadas/v{i:02d}-{_chave(props)}.webm"))
    for i, c in enumerate(p["cartoes"]):
        props = {k: c[k] for k in ("ini", "fim", "titulo", "tt", "itens", "final") if k in c}
        out.append((c["ini"], c["fim"], f"{trab}/camadas/c{i:02d}-{_chave(props)}.webm"))
    falta = [a for _, _, a in out if not os.path.exists(a)]
    if falta:
        sys.exit(f"Faltam {len(falta)} camadas. Rode antes: edicao.py camadas {trab}")
    return out


# ---------------------------------------------------------------- montar
def expr_zoom(zs, total):
    pts = [(t, z) for t, z in zs] + [(total + 1, 1.0)]
    termos = [f"{z - 1:.2f}*gte(it,{a})*lt(it,{b})" for (a, z), (b, _) in zip(pts, pts[1:]) if z != 1.0]
    return "1+" + "+".join(termos) if termos else "1"


def montar(trab, janela=None):
    p = plano(trab)
    lista, total = trechos(p)
    teste = janela is not None
    w0, w1 = janela if teste else (0.0, total)
    ins, filtros, partes = [], [], []

    # pedaços de cada vídeo que caem na janela
    for arq, ini, fim, base in lista:
        a, b = max(w0, base), min(w1, base + fim - ini)
        if b <= a:
            continue
        n = sum(1 for x in ins if x == "-i")
        ins += ["-ss", f"{ini + a - base:.3f}", "-to", f"{ini + b - base:.3f}", "-i", arq]
        filtros.append(f"[{n}:v]setpts=PTS-STARTPTS,fps=30000/1001[pv{n}];[{n}:a]asetpts=PTS-STARTPTS,aresample=48000[pa{n}]")
        partes.append(n)
    if not partes:
        sys.exit("A janela de teste não cai em nenhum trecho da aula.")
    filtros.append("".join(f"[pv{n}][pa{n}]" for n in partes) + f"concat=n={len(partes)}:v=1:a=1[lv][la]")
    dur = w1 - w0

    zs = [(t - w0, z) for t, z in p.get("zooms", [])]
    zs = [(max(0.0, t), z) for t, z in zs]
    rx, ry = p["rosto"]
    filtros.append(
        f"[lv]zoompan=z='{expr_zoom(zs, dur)}'"
        f":x='max(0,min(iw-iw/zoom,iw*{rx}-iw/zoom/2))':y='max(0,min(ih-ih/zoom,ih*{ry}-ih/zoom/2))'"
        ":d=1:s=1920x1080:fps=30000/1001,setsar=1[z0]")

    atual, k = "z0", 0
    for c_ini, c_fim, arq in lista_camadas(trab, p):
        if c_fim <= w0 or c_ini >= w1:
            continue
        idx = sum(1 for x in ins if x == "-i")
        ins += ["-c:v", "libvpx-vp9", "-i", arq]
        filtros.append(f"[{idx}:v]setpts=PTS-STARTPTS+{c_ini - w0:.3f}/TB[o{k}];[{atual}][o{k}]overlay=eof_action=pass:format=auto[m{k}]")
        atual, k = f"m{k}", k + 1

    filtros.append(
        f"[{atual}]format=yuv420p,fade=t=in:st=0:d=0.4,fade=t=out:st={dur - 0.5:.3f}:d=0.5[aulav];"
        f"[la]loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,"
        f"afade=t=in:d=0.2,afade=t=out:st={dur - 0.5:.3f}:d=0.5[aulaa]")

    os.makedirs(f"{trab}/saida", exist_ok=True)
    nome = p.get("nome", "aula")
    if teste:
        saida, mapa = f"{trab}/saida/{nome}-teste-{int(w0)}-{int(w1)}.mp4", ["-map", "[aulav]", "-map", "[aulaa]"]
    else:
        a_idx = sum(1 for x in ins if x == "-i")
        ins += ["-i", ABERTURA, "-i", ENCERRAMENTO]
        filtros.append(
            f"[{a_idx}:v]fps=30000/1001,scale=1920:1080,setsar=1,format=yuv420p[av];[{a_idx}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo[aa];"
            f"[{a_idx + 1}:v]fps=30000/1001,scale=1920:1080,setsar=1,format=yuv420p[ev];[{a_idx + 1}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo[ea];"
            "[av][aa][aulav][aulaa][ev][ea]concat=n=3:v=1:a=1[outv][outa]")
        ver = 1
        while os.path.exists(f"{trab}/saida/{nome}-v{ver}.mp4"):
            ver += 1
        saida, mapa = f"{trab}/saida/{nome}-v{ver}.mp4", ["-map", "[outv]", "-map", "[outa]"]

    script = f"{trab}/saida/filtro.txt"
    open(script, "w").write(";\n".join(filtros))
    # ffmpeg 7 ou mais novo (o verificar.sh garante): o filtro vem de arquivo com "-/filter_complex"
    cmd = [FF, "-hide_banner", "-loglevel", "error", "-stats", "-y", *ins, "-/filter_complex", script, *mapa,
           "-c:v", "h264_videotoolbox", "-b:v", "14M", "-maxrate", "20M", "-profile:v", "high",
           "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", saida]
    print("saída:", saida, flush=True)
    subprocess.run(cmd, check=True)
    print("ok", saida)


# ---------------------------------------------------------------- quadros
def quadros(trab, arq, tempos):
    os.makedirs(f"{trab}/conferencia", exist_ok=True)
    fotos = []
    for i, t in enumerate(tempos):
        f = f"{trab}/conferencia/q{i:02d}.jpg"
        subprocess.run([FF, "-v", "error", "-y", "-ss", str(t), "-i", arq, "-frames:v", "1", "-vf", "scale=640:-2", f], check=True)
        fotos.append(f)
    por_linha = 4
    linhas = [fotos[i:i + por_linha] for i in range(0, len(fotos), por_linha)]
    while len(linhas[-1]) < por_linha and len(linhas) > 1:
        linhas[-1].append(linhas[-1][-1])
    entradas, filtro, nomes = [], "", []
    for j, ln in enumerate(linhas):
        for f in ln:
            entradas += ["-i", f]
        base = sum(len(x) for x in linhas[:j])
        if len(ln) > 1:
            filtro += "".join(f"[{base + i}]" for i in range(len(ln))) + f"hstack={len(ln)}[l{j}];"
        else:
            filtro += f"[{base}]null[l{j}];"
        nomes.append(f"[l{j}]")
    filtro += ("".join(nomes) + f"vstack={len(nomes)}" if len(nomes) > 1 else f"{nomes[0]}null")
    saida = f"{trab}/conferencia/folha.jpg"
    subprocess.run([FF, "-v", "error", "-y", *entradas, "-filter_complex", filtro, saida], check=True)
    print("ok", saida)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    etapa, trab = sys.argv[1], os.path.abspath(sys.argv[2])
    os.makedirs(trab, exist_ok=True)
    if etapa == "transcrever":
        transcrever(trab, sys.argv[3:])
    elif etapa == "aula":
        aula(trab)
    elif etapa == "zooms":
        zooms(trab)
    elif etapa == "tabela":
        tabela(trab)
    elif etapa == "camadas":
        camadas(trab)
    elif etapa == "montar":
        montar(trab, (float(sys.argv[3]), float(sys.argv[4])) if len(sys.argv) >= 5 else None)
    elif etapa == "quadros":
        quadros(trab, sys.argv[3], [float(x) for x in sys.argv[4:]])
    else:
        sys.exit(__doc__)
