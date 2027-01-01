"""Offline diagnostics. All readings here are synthetic."""
from datetime import datetime
from zoneinfo import ZoneInfo
from statistics import median

Z = ZoneInfo("Europe/Madrid")

def bateria(v, controles):
    w, soc = v.get("byd_w"), v.get("byd_pct")
    if w is None:
        return {"estado": "sin potencia reciente", "indicios": []}
    estado = "reposo" if abs(w) < 35 else ("carga" if w < 0 else "descarga")
    indicios = []
    if controles.get("bloqueo") or controles.get("emergencia"):
        indicios.append("Protección activa. Revisar historial de bloqueos.")
    if controles.get("manual"):
        indicios.append("Modo manual activo.")
    if controles.get("control") is False:
        indicios.append("Control automático de HA desactivado.")
    if estado == "reposo" and soc is not None and soc <= 10.5 and (v.get("red_w") or 0) > 50:
        indicios.append("Compatible con la reserva del modelo del 10 % durante importación.")
    objetivo = controles.get("objetivo_pct")
    if soc is not None and objetivo is not None and soc >= objetivo and estado == "reposo":
        indicios.append("Se alcanzó el objetivo diario. No implica bloqueo de descarga.")
    if estado == "carga" and (v.get("fronius_ac_w") or 0) < -50:
        indicios.append("Fronius absorbe AC. Puede proceder de red o del otro inversor.")
    if estado == "descarga" and (v.get("red_w") or 0) > 50:
        indicios.append("La descarga coincide con demanda superior al aporte de los inversores.")
    return dict(estado=estado, controles=controles, indicios=indicios,
                certeza="Hipótesis. No se conoce la orden interna del inversor.")


def fases(datos, ahora):
    # Reconstrucción del laboratorio. El umbral del Wattpilot infiere el modo.
    recientes = [(int(t), r) for t, r in datos.items() if ahora-86400 <= int(t) <= ahora-300]
    salida = []
    for t, r in sorted(recientes):
        l1, l2, l3, bat, wp, ve = r
        n = 3 if wp > 4200 else 1
        for i, carga in enumerate((l1, l2, l3)):
            if carga <= 5200:
                continue
            coche = max(0, wp)/n if i < n else 0
            byd = max(0, -bat)/3
            salida.append(dict(inicio=datetime.fromtimestamp(t, Z).isoformat(), fase=i+1,
                               importacion_w=carga, wattpilot_estimado_w=round(coche),
                               byd_carga_estimada_w=round(byd), vevor_total_virtual_w=ve,
                               sin_wp_ni_carga_byd_w=round(carga-coche-byd, 1)))
    maximos = {}
    for pico in sorted(salida, key=lambda x: x["importacion_w"]):
        maximos[pico["inicio"][:10], pico["fase"]] = pico
    return dict(maximos_por_dia_fase=list(maximos.values()), tramos=len(recientes), esperados=288, excesos_fase_tramo=len(salida),
                supuestos="Medias 5 min. BYD equilibrada, Wattpilot L1 o trifásico sobre 4200 W. Vevor sin fase confirmada.")


def phase_example():
    """Simulated five-minute averages, one sample deliberately missing."""
    end = int(datetime(2026, 11, 12, 12, tzinfo=Z).timestamp())
    rows = {str(end-i*300): [900, 600, 800, 0, 0, 0] for i in range(1,288)}
    rows[str(end-600)] = [5500, 1600, 1600, -1800, 3300, 0]
    return fases(rows, end)


def weekly_example():
    """Compare the last closed day to equal-length complete days."""
    previous = [8.2, 8.4, 8.1, None, 7.9, 8.3]
    latest = 11.2
    valid = [x for x in previous if x is not None]
    if len(valid) < 4:
        return {"status": "insufficient history"}
    typical = median(valid)
    mad = median(abs(x-typical) for x in valid)
    threshold = max(1.0, .2*typical, 3*mad)
    return dict(valid_days=len(valid),median_kwh=typical,last_kwh=latest,
                review=abs(latest-typical)>threshold)


def battery_example():
    return bateria({"byd_w":0,"byd_pct":10,"red_w":600}, {"control":True})


def log_example():
    """Exercise the review workflow in a temporary directory, outside the MCP tools."""
    from pathlib import Path
    from tempfile import TemporaryDirectory
    import case_log
    with TemporaryDirectory() as folder:
        root = Path(folder)
        case = ("2026-11-12", "phase", {"excess_intervals":phase_example()["excesos_fase_tramo"]})
        for ts in (100,200):
            case_log.guardar(root,ts,[case],{"synthetic":True})
        case_log.revisar(root,1,"inconcluso",None,300)
        return case_log.informe(root)


if __name__ == "__main__":
    import json
    print(json.dumps(dict(synthetic=True, phase=phase_example(), weekly=weekly_example(),
                          battery=battery_example(), log=log_example()),indent=2,ensure_ascii=False))
