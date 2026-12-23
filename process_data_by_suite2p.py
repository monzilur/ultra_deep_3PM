import suite2p
import glob, os, shutil


def copy_and_overwrite(from_path, to_path):
    print('Copying ', from_path, ' to ', to_path)
    if os.path.exists(to_path):
        shutil.rmtree(to_path)
    shutil.copytree(from_path, to_path)


def run_suite2p_and_save_data(froot, fast_disk='/path/to/data/folder/'):
    """
    run_suite2p_and_save_data(froot, save_folder, fast_disk='/path/to/data/folder/suite2p/data/')
    :param froot:
    :param save_folder:
    :param fast_disk:
    :return:
    """
    try:
        print(froot)
        # set your options for running
        ops = suite2p.default_ops()  # populates ops with the default options
        ops['batch_size'] = 800  # default, 200: we will decrease the batch_size in case low RAM on computer
        ops['threshold_scaling'] = 1  # we are increasing the threshold for finding ROIs to limit the number of non-cell ROIs found (sometimes useful in gcamp injections)
        ops['fs'] = 6.18
        ops['nplanes'] = 1
        ops['pixelX'] = 120
        ops['pixelY'] = 120
        # ops['nonrigid'] = True
        # ops['block_size'] = int(64)
        ops['allow_overlap'] = True
        ops['cellprob_threshold'] = 1.0  # 0.0
        ops['spatial_scale'] = 2
        ops['connected'] = 0  # 0
        ops['tau'] = 0.2
        ops['two_step_registration'] = True

        db = {
            'look_one_level_down': False,  # whether to look in ALL subfolders when searching for tiffs
            'data_path': froot,
            'subfolders': [],  # choose subfolders of 'data_path' to look in (optional)
            #               'tiff_list': [filename],#sorted_files, # list of tiffs in folder * data_path *!
            'diameter': int(10),
            # 'fast_disk': fast_disk,
        }
        if os.path.isdir(db['fast_disk'] + 'suite2p'):
            shutil.rmtree(db['fast_disk'] +'suite2p')
        # run one experiment
        output_ops = suite2p.run_s2p(ops=ops, db=db)
    except Exception as e:
        print(e)


if __name__ == '__main__':
    list_of_data_folders = sorted(glob.glob('/path/to/data/folder/LFoV/20251126 GCaMP8s Mouse/Mouse2/session_*'))  # [1-4]R02/')

    for data_folder in list_of_data_folders:
        print(data_folder)
        froot = [data_folder]
        run_suite2p_and_save_data(froot)



