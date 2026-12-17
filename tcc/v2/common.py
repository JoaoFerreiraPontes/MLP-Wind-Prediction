import numpy as np, pandas as pd, warnings
from sklearn.neural_network import MLPRegressor
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.preprocessing import StandardScaler
warnings.filterwarnings("ignore")
rng = np.random.default_rng(42)
def metrics(p, y):
    p = np.asarray(p, float); y = np.asarray(y, float); e = p - y
    return {"MAE": float(np.abs(e).mean()), "RMSE": float(np.sqrt((e**2).mean())), "vies": float(e.mean()),
            "v3": float(100*((p**3).mean()/(y**3).mean()-1))}
def block_ci(e1, e2, blocks, B=2000):
    df = pd.DataFrame({"b": blocks, "s1": e1**2, "s2": e2**2})
    g = df.groupby("b").agg(s1=("s1","sum"), s2=("s2","sum")).values
    idx = rng.integers(0, len(g), size=(B, len(g))); s = g[idx].sum(1)
    red = 1 - np.sqrt(s[:,1]/s[:,0])
    return [float(np.percentile(red,2.5)), float(np.percentile(red,97.5))]
def fit_mlp(Xtr, Ytr, Xte, seed=42, hidden=(128,64), alpha=1e-2, nmax=None):
    if nmax and len(Xtr) > nmax:
        i = np.random.default_rng(seed).choice(len(Xtr), nmax, replace=False); Xtr, Ytr = Xtr[i], Ytr[i]
    s = StandardScaler().fit(Xtr)
    m = MLPRegressor(hidden_layer_sizes=hidden, activation="relu", solver="adam", alpha=alpha, learning_rate_init=1e-3,
                     max_iter=300, early_stopping=True, validation_fraction=0.1, n_iter_no_change=10, random_state=seed)
    m.fit(s.transform(Xtr), Ytr.reshape(len(Ytr), -1))
    return m.predict(s.transform(Xte)).reshape(len(Xte), -1)
def fit_gbm(Xtr, Ytr, Xte, seed=42):
    Ytr = Ytr.reshape(len(Ytr), -1)
    return np.column_stack([HistGradientBoostingRegressor(learning_rate=0.1, max_leaf_nodes=15, max_iter=300, early_stopping=True,
                            random_state=seed).fit(Xtr, Ytr[:,j]).predict(Xte) for j in range(Ytr.shape[1])])
def load_rn():
    D = pd.read_csv("/home/claude/tcc/dados/sup3rwind_mato_grande_2022.csv")
    D.columns = ["Y","M","Dd","H","mi","v10","v40","v100","v160","v200"]
    D["t"] = pd.to_datetime(dict(year=D.Y, month=D.M, day=D.Dd, hour=D.H, minute=D.mi)) - pd.Timedelta(hours=3)
    D = D[D.t.dt.year == 2022]
    cols = ["v10","v40","v100","v160","v200"]
    D = D.drop_duplicates("t").dropna()
    for c in cols: D = D[D[c].between(0,50)]
    for c in cols:
        q1,q3 = D[c].quantile([.25,.75]); i=q3-q1; D = D[D[c].between(q1-3*i, q3+3*i)]
    D["h"] = D.t.dt.hour + D.t.dt.minute/60; D["hr"] = D.t.dt.hour
    D["hs"] = np.sin(2*np.pi*D.h/24); D["hc"] = np.cos(2*np.pi*D.h/24); D["mes"] = D.t.dt.month
    D["dv"] = D.v40 - D.v10; D["dvh"] = D.v100 - D.v40
    return D.reset_index(drop=True)
