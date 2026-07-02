import time
import logging

from brainflow.board_shim import BoardShim, BrainFlowInputParams, BoardIds, BrainFlowPresets


def main():
    BoardShim.enable_dev_board_logger()
    logging.basicConfig(level=logging.INFO)

    params = BrainFlowInputParams()
    # Native BLE: do NOT set serial_port. Give discovery plenty of time.
    params.timeout = 30
    # params.serial_port = "COM6"
    # If several Muses are nearby, pin the one you want (from the scan log it's Muse-8711):
    # params.serial_number = "Muse-8711"
    params.other_info = "p21"   # 5 EEG values; or try "p21"

    board_id = BoardIds.MUSE_2016_BOARD  # 41, native BLE (no dongle)
    # board_id = BoardIds.MUSE_2016_BLED_BOARD

    board = BoardShim(board_id, params)

    # Show how BrainFlow lays out the rows for this board
    print("EEG channels:", BoardShim.get_eeg_channels(board_id))
    print("Sampling rate:", BoardShim.get_sampling_rate(board_id))

    try:
        board.prepare_session()
        board.start_stream()
        print("Streaming... collecting 5 seconds of data")

        # Give the Muse a moment to actually start pushing packets
        time.sleep(5)

        data = board.get_board_data()  # DEFAULT_PRESET = EEG
        print("Data shape (rows, samples):", data.shape)

        eeg_channels = BoardShim.get_eeg_channels(board_id)
        if data.shape[1] == 0:
            print(">>> No samples arrived. Connection worked but data is not flowing.")
        else:
            for ch in eeg_channels:
                row = data[ch]
                print(f"channel {ch}: {row.shape[0]} samples, first 5 = {row[:5]}")

    except BaseException:
        logging.warning("Exception", exc_info=True)
    finally:
        if board.is_prepared():
            print("Releasing session")
            board.release_session()


if __name__ == "__main__":
    main()