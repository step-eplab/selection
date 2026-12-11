#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Dec  8 18:58:59 2026

@author: fedora
"""

import json

import streamlit as st
from sidebar import run as run_sidebar
from page import run as run_page

config_path = './data/configs.json'

with open(config_path, 'r') as file:
    configs = json.load(file)

dir_CLC = configs['dir_CLC']
dir_BLS = configs['dir_BLS']
path_per = configs['path_per']
dir_conf = configs['dir_conf']

st.set_page_config(layout="wide")

(g_inx, i_lc, flc_norm_lvl, show_clc, k_fold, fi0, 
sigma, n_clip, n_av, sigma2, n_clip2, N, df_gap) = run_sidebar(dir_CLC, dir_BLS, path_per)

run_page(dir_CLC, dir_BLS, path_per, dir_conf,
         g_inx, i_lc,  flc_norm_lvl, show_clc, k_fold, fi0, 
         sigma, n_clip, n_av, sigma2, n_clip2, N, df_gap)

