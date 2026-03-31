import subprocess
import time
import os
from codecarbon import OfflineEmissionsTracker

def executar_com_codecarbon_python(
    exe="./mult",
    args=("m1", "m2", "6"),
    country_code="BRA",
    pasta_saida="resultados_codecarbon"
):
    """
    Executa um programa e mede consumo energético com CodeCarbon (API Python).
    
    Retorna:
        dict com energia (kWh, J), duração (s) e emissões
    """
    if(not os.path.exists(pasta_saida)):
        os.makedirs(pasta_saida)


    tracker = OfflineEmissionsTracker(
        country_iso_code=country_code,
        output_dir=pasta_saida,
        save_to_file=True
    )

    # Inicia medição
    tracker.start()

    inicio = time.time()

    try:
        subprocess.run([exe, *args], check=True)
    except subprocess.CalledProcessError:
        tracker.stop()
        print("❌ Erro ao executar o programa.")
        return None

    fim = time.time()

    # Finaliza medição
    emissoes = tracker.stop()

    duracao = fim - inicio
    energia_kwh = tracker._total_energy.kWh  # acesso interno (funciona na prática)
    energia_j = energia_kwh * 3.6e6

    return {
        "energia_kwh": energia_kwh,
        "energia_j": energia_j,
        "duracao_s": duracao,
        "emissoes_kg": emissoes
    }

resultado = executar_com_codecarbon_python(
    exe="./mult",
    args=("m1", "m2", "6")
)

print(resultado)