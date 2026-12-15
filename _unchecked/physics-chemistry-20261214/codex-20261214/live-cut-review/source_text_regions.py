"""Propose original-paper text rectangles; boundary and personal review still required."""

def box(doc, page, x0, y0, x1, y1):
    rect = doc[page - 1].rect
    return [page, round(x0 / rect.width, 6), round(y0 / rect.height, 6),
            round(x1 / rect.width, 6), round(y1 / rect.height, 6)]


def text_regions(doc, page, rect, maximum_width=250):
    words = [w for w in doc[page - 1].get_text('words')
             if rect[0] <= (w[0] + w[2]) / 2 <= rect[2]
             and rect[1] <= (w[1] + w[3]) / 2 <= rect[3]]
    lines = []
    for word in sorted(words, key=lambda w: (w[1], w[0])):
        line = next((line for line in lines if abs(line[0][1] - word[1]) < 3), None)
        if line is None:
            lines.append([word])
        else:
            line.append(word)
    regions = []
    for line in lines:
        line.sort(key=lambda w: w[0])
        pieces, piece = [], []
        for word in line:
            if piece and word[2] - piece[0][0] > maximum_width:
                pieces.append(piece); piece = []
            piece.append(word)
        if piece:
            pieces.append(piece)
        if len(pieces) > 1 and pieces[-1][-1][2] - pieces[-1][0][0] < 30:
            pieces[-2].extend(pieces.pop())
        for piece in pieces:
            regions.append(box(doc, page, min(w[0] for w in piece) - 2,
                               min(w[1] for w in piece) - 2,
                               max(w[2] for w in piece) + 2,
                               max(w[3] for w in piece) + 2))
    return regions
