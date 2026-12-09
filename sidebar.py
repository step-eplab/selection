#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Dec  8 19:04:08 2026

@author: fedora
"""

import numpy as np
import streamlit as st
from funcs import getGInxLC, read_excel

def update_from_slider():
    p = st.session_state.p_slider
    st.session_state.p_win = p
    st.session_state.p_input = p
    st.session_state.p_select = p
    
def update_from_input():
    p = st.session_state.p_input
    st.session_state.p_win = p
    st.session_state.p_slider = p
    st.session_state.p_select = p
    
def update_from_select():
    p = st.session_state.p_select
    st.session_state.p_win = p
    st.session_state.p_input = p
    st.session_state.p_slider = p

def run(dir_CLC, dir_BLS, path_per):
    ###### Folded LC
    st.sidebar.markdown('# Folded LC')
    
    ### general fields
    if 'G_inx' not in st.session_state:
        G_inx, files, fmt = getGInxLC(dir_CLC)
        if len(G_inx)==0:
            st.error('empty LC folder')
        G_inx_pdg, _, _ = getGInxLC(dir_BLS)
    
        st.session_state.G_inx = G_inx
        st.session_state.G_inx_pdg = G_inx_pdg
    else:
        G_inx = st.session_state.G_inx
        G_inx_pdg = st.session_state.G_inx_pdg
    
    # widgets
    only_with_pdg = st.sidebar.checkbox('g_inx with PDG only',
                                        help="Показывать только те индексы, у которых есть периодограмма")
    if only_with_pdg:
        G_inx = G_inx[np.isin(G_inx, G_inx_pdg)]
    
    c_s0_00, c_s0_01 = st.sidebar.columns(2)
    g_inx = c_s0_00.selectbox(
                            label=f'g_inx (len {len(G_inx)})',
                            options=G_inx,
                            index=0,
                            help="Выбрать/ввести индекс"
                            )
    i_lc = c_s0_01.selectbox(
                            label='lc_name',
                            options=np.arange(10),
                            index=0,
                            help='Выбрать версию CLC (отличаются звездой сравнения)'
                            )
    
    c10, c11 = st.sidebar.columns(2)
    flc_norm_lvl = c10.checkbox('Norm FLC lvl',
                                help='Смещать медиану точек одного периода на 0')
    show_clc = c10.checkbox('Show CLC',
                            help='Показать полные кривые блеска и периодограмму. Требует больше вычислительных ресурсов (замедляет процесс, без надобности отключать). Настройки отображения устанавливать в разделе Calibrated LC')
    ### period fields
    p_win0 = 50
    # initialisation
    for key in ("p_win", "p_input", "p_slider", 'p_select'):
        if key not in st.session_state:
            st.session_state[key] = p_win0
    if "pending_p_win" not in st.session_state:
        st.session_state.pending_p_win = None
    if "last_pdg_point" not in st.session_state:
        st.session_state.last_pdg_point = None
    if st.session_state.pending_p_win is not None:
        p = st.session_state.pending_p_win
        st.session_state.p_win = p
        st.session_state.p_input = p
        st.session_state.p_slider = p
        st.session_state.p_select = p
        st.session_state.pending_p_win = None
    
    # widgets
    st.sidebar.divider()
    P = read_excel(path_per)
    # p_win from Periods_win select
    if g_inx in P.g_inx.values:
        p_wins = np.unique(P.loc[P.g_inx==g_inx, 'per'].values)
        if len(p_wins)>0:
            st.sidebar.selectbox(
                label='p_wins',
                options=p_wins,
                key="p_select",
                index=None,
                on_change=update_from_select,
                placeholder=f'Choose from {len(p_wins)} p_wins',
                help='Если звезда есть в Periods_F5.xlsx, то можно выбрать периоды из таблицы'
                )
    # p_win from slider
    st.sidebar.slider(
        "Период, ч (грубо)",
        min_value=0.1,
        max_value=200.0,
        step=0.1,
        key="p_slider",
        on_change=update_from_slider,
        help='Ввести период'
    ) 
    # p_win from input
    c_s1_01, c_s1_02 = st.sidebar.columns(2)
    dt = c_s1_01.number_input(
        'Шаг dt, сек',
        min_value=0.1,
        max_value=3600.0,
        value=1.0,
        step=1.0,
        help='Шаг изменения в секундах для точной настройки периода'
    )
    c_s1_02.number_input(
        "Период, ч (точно)",
        min_value=0.100,
        max_value=1000.000,
        step=dt / 3600,
        key="p_input",
        format="%.5f",
        on_change=update_from_input,
    )
    
    ### FLC plot settings
    st.sidebar.divider()
    # k_fold, fi0 for FLC (t_f = (t%per / per + fi_0)%1, per = p_win*k_fold)
    c_s1_10, c_s1_11 = st.sidebar.columns(2)
    k_fold = c_s1_10.number_input(
        'k_fold',
        min_value=0.1,
        max_value=100.0,
        value=1.0,
        step=1.0,
        help='Коэффициент к выбранному периоду для FLC (если 2, то будет отображаться FLC с периодом 2P и т.д.)'
    )
    fi0 = c_s1_11.number_input(
        'fi0',
        min_value=0.0,
        max_value=1.0,
        value=0.0,
        step=0.1,
        help='Смещение по фазе относительно начального положения'
    )
    # sigma, n_clip for FLC sigma_clip
    c_s1_20, c_s1_21 = st.sidebar.columns(2)
    sigma = c_s1_20.number_input(
        'sigma_clip',
        min_value=0,
        max_value=100,
        value=10,
        help='Стандартное отклонение sigma для sigma_clip FLC (отбрасываются все точки, лежащие дальше, чем sigma от median sigma_n раз)'
        )
    n_clip = c_s1_21.number_input(
        'sigma_n',
        min_value=0,
        max_value=10,
        value=1,   
        help='Количество повторений для sigma_clip FLC (отбрасываются все точки, лежащие дальше, чем sigma от median sigma_n раз)'
        )
    
    c_s1_30, c_s1_31 = st.sidebar.columns(2)
    n_av = c_s1_30.number_input(
        'n_av',
        min_value=24,
        max_value=1000,
        value=24,
        step=5,
        help='Количество точек для усредненной линии'
        )
    
    ###### Calibrated LC
    st.sidebar.markdown("# Calibrated LC")
    c_s2_10, c_s2_11 = st.sidebar.columns(2)
    c_s2_20, c_s2_21 = st.sidebar.columns(2)
    # sigma, n_clip for CLC sigma_clip
    sigma2 = c_s2_10.number_input(
        'sigma_clip2',
        min_value=0,
        max_value=100,
        value=10,
        help='Стандартное отклонение sigma для sigma_clip CLC (отбрасываются все точки, лежащие дальше, чем sigma от median sigma_n раз)'
        )
    n_clip2 = c_s2_11.number_input(
        'sigma_n2',
        min_value=0,
        max_value=10,
        value=1,
        help='Количество повторений для sigma_clip CLC (отбрасываются все точки, лежащие дальше, чем sigma от median sigma_n раз)'
        )
    # N -> num of LC, df_gap -> df between lc in sigma for CLC 
    N = c_s2_20.number_input(
        'N_lc',
        min_value=1,
        max_value=10,
        value=3,
        help='Количество кривых блеска CLC (соответствуют lc_name в FLC)'
        )
    df_gap = c_s2_21.number_input(
        'df_gap_lc (sigma)',
        min_value=0,
        max_value=10,
        value=2,
        help='Расстояние между median кривых блеска CLC в единицах станртных отклонений sigma'
        )
    
    return g_inx, i_lc,  flc_norm_lvl, show_clc, k_fold, fi0, sigma, n_clip, n_av, sigma2, n_clip2, N, df_gap