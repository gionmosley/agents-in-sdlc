"""Cut a cleaned VO line at the quietest point just before a given word (drops a garbled lead-in)."""
import sys, json, subprocess, numpy as np, vo_clean as V
def trim(path, word):
    ws = V.words_of(V.load(path)); st = [w for w in ws if V.norm(w[0]) == word][0][1]
    a = V.load(path); SR = V.SR; hop = SR // 200
    lo, hi = max(0, int((st - 0.3) * SR)), int((st + 0.03) * SR)
    e = np.array([np.abs(a[i:i + hop]).mean() for i in range(lo, hi, hop)]); cut = lo + int(np.argmin(e)) * hop
    b = a[cut:].copy(); n = int(0.012 * SR); b[:n] *= np.linspace(0, 1, n); b = np.concatenate([np.zeros(int(0.02 * SR)), b])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', path], input=b.astype(np.float32).tobytes(), check=True)
    return V.words_of(V.load(path)), len(b) / SR
if __name__ == "__main__":
    print(json.dumps(trim(sys.argv[1], sys.argv[2])))
