from .text import sliding_windows


def _vectors(pretrained_emb, emb_size, context):
    for token in context:
        try:
            vector = pretrained_emb[token]
        except KeyError:
            continue
        if len(vector) != emb_size:
            raise ValueError("embedding length does not match emb_size")
        yield vector


def _mean(vectors):
    totals = None
    for count, vector in enumerate(vectors, 1):
        if totals is None:
            totals = list(vector)
        else:
            totals = [a + b for a, b in zip(totals, vector)]
    if totals is not None:
        return [value / count for value in totals]


def _maximum(vectors, emb_size):
    result = None
    for vector in vectors:
        if vector is not None:
            result = list(vector) if result is None else list(map(max, result, vector))
    return [0] * emb_size if result is None else result


def doc2vec_aver(pretrained_emb, emb_size, context):
    """Average each dimension over tokens with known embeddings."""
    result = _mean(_vectors(pretrained_emb, emb_size, context))
    return [0] * emb_size if result is None else result


def doc2vec_max(pretrained_emb, emb_size, context):
    """Take the maximum of each dimension over known tokens."""
    return _maximum(_vectors(pretrained_emb, emb_size, context), emb_size)


def doc2vec_concat(pretrained_emb, emb_size, context):
    """Concatenate the mean and max vectors, in that order."""
    tokens = list(context)
    return (doc2vec_aver(pretrained_emb, emb_size, tokens)
            + doc2vec_max(pretrained_emb, emb_size, tokens))


def doc2vec_hier(pretrained_emb, emb_size, context, windows):
    """Max-pool the means of sliding windows containing known tokens."""
    if type(windows) is not int or windows <= 0:
        raise ValueError("windows must be a positive integer")
    blocks, _ = sliding_windows(list(context), windows)
    means = (_mean(_vectors(pretrained_emb, emb_size, block)) for block in blocks)
    return _maximum(means, emb_size)


def dot(A, B):
    if len(A) != len(B):
        raise ValueError("vector lengths must match")
    return sum(a * b for a, b in zip(A, B))


def cosine_similarity(vector1, vector2):
    """Return zero for zero-norm vectors, including the legacy scalar zero."""
    if any(isinstance(v, (int, float)) and v == 0 for v in (vector1, vector2)):
        return 0
    numerator = dot(vector1, vector2)
    norm = dot(vector1, vector1) ** .5 * dot(vector2, vector2) ** .5
    return numerator / norm if norm else 0
