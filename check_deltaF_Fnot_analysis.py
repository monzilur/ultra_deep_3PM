import os
import numpy as np
import matplotlib.pyplot as plt
from m1dls import event_aligned_plot_functions as pf
from m1dls import prettyplot as prplt

filename = '100kHz_2'
data_folder = '/path/to/data/folder/Fig2/CA1/' + filename + '/'
dff = np.load('saved_data/' + filename + '.npy')

fig = plt.figure(figsize = (5,5))
prplt.set_fontsize(14)
yy = dff[1][1660:1775]
tt = np.arange(len(yy))/6.18
plt.plot(tt, yy, '-k')
plt.xlabel('Time (s)')
plt.ylabel(pf.deltaFF0_string)
plt.tight_layout()
pf.save_figure(fig, data_folder + 'single spike', png='on')
plt.show()