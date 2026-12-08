#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Dec  8 19:04:39 2026

@author: fedora
"""

import os
import numpy as np
import streamlit as st
import plotly.graph_objects as go

from funcs import get_LC, get_FLC, plot_FLC, plot_hist, plot_CLC, plot_PDG, read_npy


def run(dir_CLC, dir_BLS, path_per, dir_conf, 
        g_inx, i_lc,  flc_norm_lvl, show_clc, k_fold, fi0, sigma, n_clip, n_av, sigma2, n_clip2, N, df_gap):

    file_lc = dir_CLC + 'CLC_' +  str(g_inx) + '.npy'
    file_pdg = dir_BLS + f'BLS_{g_inx}.npy'
    file_per = dir_conf + 'P_BLS_test.npy'
    
    LC, JD, t, f0 = get_LC(file_lc, i_lc)
    
    p_win = st.session_state.p_win
    
    f, t_f, n_f = get_FLC(f0, sigma, n_clip, t, p_win, k_fold, fi0, flc_norm_lvl)
    
    if "lc_mask" not in st.session_state:
        st.session_state.lc_mask = None
    
    Pers = read_npy(file_per)    
    
    # widgets
    c_p_00, c_p_01 = st.columns([3, 1])
    c_p_10, c_p_11 = st.columns([3, 1])
    
    # plot FLC
    fig_00 = plot_FLC(t_f, f, n_av)
    event2 = c_p_00.plotly_chart(
            fig_00,
            on_select="rerun",
            selection_mode="box",
            key="flc"
        )
    if event2.selection.box:
        box = event2.selection.box[0]
        x1, x2 = np.sort(box['x'])
        st.session_state.lc_mask = (t_f > x1) & (t_f < x2)
    
    # plot hist
    fig_01 = plot_hist(f0, f)
    c_p_01.pyplot(fig_01, width='content')
    
    if show_clc:
        # plot CLC
        fig_10, Y = plot_CLC(f, LC, t, df_gap, sigma2, n_clip2, N)
        if st.session_state.lc_mask is not None:
            for i in range(N):
                u = st.session_state.lc_mask
                if len(u)==len(JD):
                    fig_10.add_trace(go.Scattergl(
                        x=t[u], 
                        y=Y[i][u],
                        mode='markers',
                        name=str(i) + '_m',
                        marker=dict(color='black')
                        ))
        c_p_10.plotly_chart(fig_10)   
        # plot PDG
        if os.path.isfile(file_pdg):
            fig_11 = plot_PDG(file_pdg, Pers)
            event = c_p_11.plotly_chart(
                fig_11,
                on_select="rerun",
                selection_mode="points",
                key="my_chart",
                )     
            if event.selection.points:
                point = event.selection.points[0]
                point_id = (point["curve_number"], point["point_index"])
                if point_id != st.session_state.last_pdg_point:
                    st.session_state.last_pdg_point = point_id
                    st.session_state.pending_p_win = float(point["x"])
                    st.rerun()
        else:
            c_p_11.error('PDG not found')