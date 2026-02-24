import pandas as pd

import pandas as pd
from datetime import datetime, timedelta

def coletar_consumo_pcm(csv_path, tempo_inicio_execucao, tempo_execucao_segundos):
    """
    Calcula energia líquida do processo usando:
    - colunas ('System','Date')
    - colunas ('System','Time')
    - colunas ('System','Proc Energy (Joules)')
    """

    # ----------------------------
    # 1) Ler CSV com duplo header
    # ----------------------------
    df = pd.read_csv(csv_path, header=[0, 1])
    df = df.dropna(axis=1, how="all")

    # ----------------------------
    # 2) Criar coluna datetime
    # ----------------------------
    try:
        data_col = df[("System", "Date")]
        hora_col = df[("System", "Time")]
    except KeyError:
        raise ValueError("Colunas ('System','Date') ou ('System','Time') não encontradas.")

    # Combina Date + Time
    timestamps = pd.to_datetime(data_col + " " + hora_col, errors="coerce")

    # ----------------------------
    # 3) Coluna de energia
    # ----------------------------
    try:
        energia = pd.to_numeric(
            df[("System", "Proc Energy (Joules)")],
            errors="coerce"
        )
    except KeyError:
        raise ValueError("Coluna ('System','Proc Energy (Joules)') não encontrada.")

    dados = pd.DataFrame({
        "timestamp": timestamps,
        "energia": energia
    }).dropna()

    # ----------------------------
    # 4) Definir intervalo
    # ----------------------------
    tempo_fim = tempo_inicio_execucao + timedelta(seconds=tempo_execucao_segundos)

    # ----------------------------
    # 5) Média normal (antes do processo)
    # ----------------------------
    antes = dados[dados["timestamp"] < tempo_inicio_execucao]

    if antes.empty:
        raise ValueError("Não há medições antes do início do processo.")

    media_normal = antes["energia"].mean()

    # ----------------------------
    # 6) Intervalo do processo
    # ----------------------------
    durante = dados[
        (dados["timestamp"] >= tempo_inicio_execucao) &
        (dados["timestamp"] <= tempo_fim)
    ]

    if durante.empty:
        raise ValueError("Nenhuma medição encontrada no intervalo do processo.")

    soma_intervalo = durante["energia"].sum()
    n_medicoes = len(durante)

    # ----------------------------
    # 7) Energia líquida
    # ----------------------------
    energia_liquida = soma_intervalo - (media_normal * n_medicoes)

    return energia_liquida

import subprocess
import time
import os
import signal
def executa_programa(thread, versao):

    csv_file = "execucao.csv"

    # Remove CSV antigo
    if os.path.exists(csv_file):
        os.remove(csv_file)

    # Inicia PCM
    pcm = subprocess.Popen([
        "sudo", "./pcm/build/bin/pcm",
        "1",
        f"-csv={csv_file}"
    ])

    # Espera baseline
    time.sleep(60)
    print("Iniciando programa de verdade")
    tempo_inicio = datetime.now()

    proc = subprocess.Popen(
        ["./mult_paralelo", "m1", "m2", str(versao), str(thread)],
        stdout=subprocess.PIPE, text=True
    )

    tempo_execucao = float(proc.communicate()[0].strip())
    print("Acabou o paralelo")
    time.sleep(2)  # garante última medição

    # Encerra o PCM corretamente
    pcm.send_signal(signal.SIGINT)  # simula Ctrl+C
    energia = coletar_consumo_pcm(csv_file, tempo_inicio, tempo_execucao)

    return tempo_execucao, energia

print(executa_programa(2,6))