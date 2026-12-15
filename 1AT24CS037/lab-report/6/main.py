"""Manual-aligned NumPy Transformer encoder, including odd dimensions."""
from pathlib import Path
import numpy as np
import math

CASES = {
    "2 x 3": np.array([[.1,.8,.4],[.7,.2,.9]]),
    "4 x 5": np.array([[.2,.5,.1,.8,.4],[.9,.3,.7,.2,.6],
                      [.4,.8,.2,.9,.1],[.1,.6,.5,.3,.8]]),
    "5 x 8": np.array([[1.1,.2,.3,.4,.5,.6,.7,.8],
                      [.8,1.7,.6,.5,.4,.3,.2,.1],
                      [.1,.2,1.3,.4,.5,.6,.7,.8],
                      [.9,.8,.7,1.6,.3,.2,.1,0.],
                      [.5,.4,.3,.2,1.1,.6,.7,.8]])
}

def get_positional_encoding(sequence_length, embedding_dim):
    position = np.arange(sequence_length)[:, None]
    div_term = np.exp(np.arange(0, embedding_dim, 2) *
                      -(math.log(10000.0) / embedding_dim))
    pe = np.zeros((sequence_length, embedding_dim))
    pe[:, 0::2] = np.sin(position * div_term)
    # Odd dimensions in the first two manual test cases need this slice.
    pe[:, 1::2] = np.cos(position * div_term[:embedding_dim//2])
    return pe

def scaled_dot_product_attention(query, key, value):
    scores = query @ key.T / math.sqrt(key.shape[-1])
    scores -= scores.max(axis=-1, keepdims=True)
    exp = np.exp(scores)
    weights = exp / exp.sum(axis=-1, keepdims=True)
    return weights @ value, weights

def layer_norm(x, epsilon=1e-6):
    return (x - x.mean(axis=-1, keepdims=True)) / np.sqrt(
        x.var(axis=-1, keepdims=True) + epsilon)

def feed_forward_network(x, w1, b1, w2, b2):
    return np.maximum(0, x @ w1 + b1) @ w2 + b2

def encode(input_sequence):
    length, dim = input_sequence.shape
    pe = get_positional_encoding(length, dim)
    np.random.seed(42)
    w_q = np.random.rand(dim, dim)
    w_k = np.random.rand(dim, dim)
    w_v = np.random.rand(dim, dim)
    x = input_sequence + pe
    q, k, v = x @ w_q, x @ w_k, x @ w_v
    attention, weights = scaled_dot_product_attention(q,k,v)
    attention_norm = layer_norm(attention + x)
    hidden_dim = 2 * dim
    np.random.seed(42)
    w1 = np.random.rand(dim, hidden_dim)
    b1 = np.random.rand(hidden_dim)
    w2 = np.random.rand(hidden_dim, dim)
    b2 = np.random.rand(dim)
    ffn = feed_forward_network(attention_norm, w1,b1,w2,b2)
    output = layer_norm(ffn + attention_norm)
    cosine = np.sum(input_sequence * output, axis=1) / (
        np.linalg.norm(input_sequence, axis=1) *
        np.linalg.norm(output, axis=1))
    assert output.shape == input_sequence.shape
    assert np.allclose(weights.sum(axis=1),1)
    return pe, q,k,v,attention,weights,attention_norm,ffn,output,cosine

if __name__ == "__main__":
    np.set_printoptions(precision=4, suppress=True)
    for name, matrix in CASES.items():
        pe,q,k,v,att,w,norm,ffn,out,cos = encode(matrix)
        print("\nTEST CASE:", name)
        for label, a in [("Input",matrix),("Positional encoding",pe),
                         ("Query",q),("Key",k),("Value",v),
                         ("Attention output",att),("Attention weights",w),
                         ("Residual + LayerNorm",norm),("FFN",ffn),
                         ("Contextual embeddings",out)]:
            print(label, "shape:", a.shape, "\n", a)
        print("Attention row sums:",w.sum(axis=1))
        print("Cosine similarity, input vs output:",cos)
