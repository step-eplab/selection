#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Dec  8 19:04:49 2026

@author: fedora
"""

import os
import numpy as np
import pandas as pd
import streamlit as st

import matplotlib.pyplot as plt
import plotly.graph_objects as go
from scipy.stats import binned_statistic

@st.cache_data
def read_excel(path):
    df = pd.read_excel(path)
    return df

@st.cache_data
def getGInxLC(dir_LC, field='F1', ver_LC='V6'):
   # if field=='F1':
    #    if ver_LC=='V6':
    files = pd.Series(os.listdir(dir_LC))
    splt = files.str.split('_').str[1].str.split('.')
    G_inx = splt.str[0].astype(int).values
    inx = np.argsort(G_inx)
    fmt = splt[0][1]
    return G_inx[inx], files[inx], fmt




@st.cache_data
def read_npy(path):
    arr = np.load(path)
    return arr



@st.cache_data  
def fold(t, per, fi_0=0):
    t_f = (t%per / per + fi_0)%1
    n = np.int32(t//per) + 1
    return t_f, n

@st.cache_data  
def sigma_clip(y, lvl=3, n=1):
    med = np.nanmedian(y)
    std = np.nanstd(y)
    u = np.zeros(len(y), dtype=bool)
    for i in range(n):
        u |= abs(y - med) > lvl * std
        y[u] = np.nan
    return y

@st.cache_data  
def get_LC(file, i_lc):
    LC = read_npy(file).T
    JD = LC[10]
    t = LC[11]
    f0 = LC[i_lc]
    return LC, JD, t, f0

@st.cache_data  
def fit_bin(x, y, n, sig_ret=0):
    X = np.linspace(np.min(x), np.max(x), n)

    Y_av, _, _ = binned_statistic(
        x,
        y,
        statistic='median',
        bins=X
    )

    X_av = (X[:-1] + X[1:]) / 2

    return X_av, Y_av


@st.cache_data 
def get_FLC(f0, sigma, n_clip, t, p_win, k_fold, fi0, flc_norm_lvl):
    f = sigma_clip(f0, sigma, n_clip)
    t_f, n_f = fold(t, p_win * k_fold, fi0)    
    if flc_norm_lvl:
        for n in np.unique(n_f):
            u_f = n==n_f
            f[u_f] = f[u_f] - np.nanmedian(f[u_f])
    f = -f
    #f = 10**(-f/2.5)
    #f = f - np.nanmedian(f)
    return f, t_f, n_f

@st.cache_data
def plot_FLC(t_f, f, n_av=24):
    fig = go.Figure()
    fig.add_trace(go.Scattergl(
        x=t_f,
        y=f,
        mode="markers",
        marker=dict(size=4),
        name="FLC"
    ))
    fig.update_layout(
        template="plotly_white",
        xaxis_title="t",
        yaxis_title="f",
    )

    X_av, Y_av = fit_bin(t_f, f, n_av)
    fig.add_trace(go.Scattergl(
        x=X_av,
        y=Y_av,
        mode='lines',
        marker=dict(color='black')
        ))
    return fig

@st.cache_data
def plot_hist(f1, f2):
    fig, ax = plt.subplots(figsize=(3,3))
    for f in f1, f2:
        ax.hist(f, np.arange(-1, 1, 0.05), alpha=0.5)
    ax.set_xlim(-1, 1)
    return fig
    

@st.cache_data
def plot_CLC(f, LC, t, df_gap, sigma2, n_clip2, N):
    sig = np.nanstd(f)
    Y = (1 - LC[:10].T + np.arange(10) * sig * df_gap).T
    fig = go.Figure()
    for i in range(N):
        y = Y[i]
        y = sigma_clip(y, sigma2, n_clip2)
        fig.add_trace(go.Scattergl(
            x=t, 
            y=Y[i],
            mode='markers',
            name=str(i)
            ))

    return fig, Y

@st.cache_data   
def plot_PDG(file_pdg, Pers):
    pdg = np.load(file_pdg)
    fig = go.Figure()
    for pwr in pdg:
        fig.add_trace(go.Scattergl(
            x=Pers, 
            y=pwr, 
            mode="lines+markers")
            )
    return fig
