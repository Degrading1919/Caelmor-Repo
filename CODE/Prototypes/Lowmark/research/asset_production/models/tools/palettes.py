# Caelmor palettes from the Equipment Material Identity Standard (approved 26 December 2026).
# Ramps run shadow, secondary, primary, highlight. 'acc' is the family accent, 'wrap' its grip.
def R(sh, se, pr, hi): return (sh, se, pr, hi)
METAL = {
 'copper':      dict(metal=R('#4e2519', '#8f4a2c', '#b8653a', '#eaa878'), acc='#6f9a80', wood='common', wrap=R('#6d5b3c', '#a8946a', '#d8c69c', '#f0e4c4')),
 'iron':        dict(metal=R('#211f1f', '#3e3b39', '#55524e', '#a09b94'), acc='#8a5a3c', wood='common', wrap=R('#2e1c11', '#5a3a24', '#7a5236', '#a87a54')),
 'steel':       dict(metal=R('#2e343c', '#6a7480', '#929ca5', '#eef3f6'), acc='#2f3a4a', wood='riverash', wrap=R('#14161c', '#2b2a33', '#3d3b45', '#6c6872')),
 'cinderbrand': dict(metal=R('#0f0e12', '#25232a', '#3b3842', '#8b8896'), acc='#7d3a2c', wood='bogoak', wrap=R('#5e574c', '#938a7b', '#bdb4a3', '#ddd6c8')),
 'stillsilver': dict(metal=R('#4b7484', '#a9c0c6', '#dce6e6', '#ffffff'), acc='#5fb0a0', wood='stillwillow', wrap=R('#2f3a22', '#566840', '#7a8c58', '#a9b886')),
 'skirl':       dict(metal=R('#232f47', '#465c80', '#6580a8', '#c3d3ea'), acc='#e6dcc2', wood='stormwood', wrap=R('#8f8163', '#cbbf9f', '#e6dcc2', '#f8f3e4')),
 'mirewrought': dict(metal=R('#1d1c12', '#383a1e', '#525629', '#a3a56c'), acc='#9a4e2f', wood='bogoak', wrap=R('#1c130d', '#3a281c', '#533b2a', '#7f624a')),
 'ashsteel':    dict(metal=R('#342924', '#6f5e53', '#a08c7c', '#dccdbd'), acc='#e0641e', wood='ventpine', wrap=R('#1f120b', '#40281a', '#5c3b27', '#8d6245')),
 'hollowglass': dict(metal=R('#080607', '#1b1719', '#2a2427', '#5b5257'), acc='#c62f3c', wood='bogoak', wrap=R('#0d0b0b', '#1f1b1a', '#352e2c', '#5f5550')),
 'deepwrought': dict(metal=R('#2a1c27', '#5b3e50', '#80596f', '#c3a3b6'), acc='#b08a45', wood='bogoak', wrap=R('#4d4a46', '#807b74', '#a8a299', '#cdc8be')),
 'dawnmetal':   dict(metal=R('#8c7040', '#d3b46c', '#efd896', '#fffdf2'), acc='#fffaf0', wood='firstwood', wrap=R('#a99c7c', '#d6cbb0', '#efe6cf', '#fffaf0')),
}
WOOD = {
 'common':      R('#3f2b1a', '#6b4b2e', '#8a6440', '#b98f63'), 'goatwillow': R('#6a5434', '#a58a5c', '#cdb282', '#ead8b0'),
 'riverash':    R('#55391b', '#8d6536', '#b3874f', '#dcb57e'), 'stillwillow': R('#34463c', '#5f7462', '#83957c', '#bccab0'),
 'stormwood':   R('#353d47', '#757f88', '#a3abb0', '#dde3e6'), 'bogoak': R('#14100e', '#2f2723', '#46392f', '#7d6a58'),
 'ventpine':    R('#28100b', '#5c2416', '#84351f', '#c9704a'), 'glasswood': R('#6b3110', '#c46f1c', '#e58a24', '#fff0d2'),
 'firstwood':   R('#857450', '#c9b98f', '#ece3cb', '#fffdf4'),
}
# Second-material ramps that a family uses as its loud accent.
GLASS = R('#4a0d18', '#8f1f2c', '#c62f3c', '#ffb39c')
STONE = R('#3f3a2d', '#6a6350', '#8a8068', '#b5ab90')
