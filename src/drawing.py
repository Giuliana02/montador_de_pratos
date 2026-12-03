import math


def plate_drawing(items, size=440):
    """Desenho do prato visto de cima: cada alimento vira uma fatia,
    do tamanho proporcional aos gramas, preenchida com a foto real."""
    center = size / 2
    radius = size * 0.36                 # a parte do prato onde fica a comida
    total = sum(item["grams"] for item in items) or 1

    # Cada fatia tem pelo menos 30 graus, para nenhum alimento sumir
    angles = [max(item["grams"] / total * 360, 30) for item in items]
    scale = 360 / sum(angles)
    angles = [a * scale for a in angles]

    slices = []
    start = -90                           # começa no topo do prato
    for index, (item, angle) in enumerate(zip(items, angles)):
        end = start + angle
        middle = math.radians((start + end) / 2)

        if len(items) == 1:
            path = None                   # um alimento só: ocupa o prato todo
        else:
            x1 = center + radius * math.cos(math.radians(start))
            y1 = center + radius * math.sin(math.radians(start))
            x2 = center + radius * math.cos(math.radians(end))
            y2 = center + radius * math.sin(math.radians(end))
            big = 1 if angle > 180 else 0
            path = (f"M{center:.1f},{center:.1f} L{x1:.1f},{y1:.1f} "
                    f"A{radius:.1f},{radius:.1f} 0 {big} 1 {x2:.1f},{y2:.1f} Z")

        # A foto fica centrada no meio da fatia e grande o bastante para cobri-la
        photo_size = radius * 2
        cx = center + radius * 0.45 * math.cos(middle) * (len(items) > 1)
        cy = center + radius * 0.45 * math.sin(middle) * (len(items) > 1)
        slices.append({
            "id": f"fatia{index}",
            "path": path,
            "photo": item["photo"],
            "name": item["name"],
            "x": round(cx - photo_size / 2, 1),
            "y": round(cy - photo_size / 2, 1),
            "photo_size": round(photo_size, 1),
        })
        start = end

    return {"size": size, "center": center, "radius": radius, "slices": slices}
