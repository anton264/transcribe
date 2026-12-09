#!.venv/bin/python3
import argparse
import os
import datetime
from pydub import AudioSegment
import ctranslate2
from faster_whisper import WhisperModel

SWEDISH_MODEL_ID = "BrassBones/kb-whisper-large-subtitle-ct2"
NON_SWEDISH_MODEL_ID = "large-v3"  # Systran/faster-whisper-large-v3

def _select_device():
    """Pick the fastest CTranslate2 backend: CUDA, then Apple Metal (MPS), then CPU."""
    if ctranslate2.get_cuda_device_count() > 0:
        return "cuda", "float16"
    try:
        # Metal backend (ctranslate2 >= 4.9, Apple silicon only).
        if "float16" in ctranslate2.get_supported_compute_types("mps"):
            return "mps", "float16"
    except (ValueError, RuntimeError):
        pass
    return "cpu", "int8"

def convert_to_mp3(input_file, output_file):
    try:
        print(f"Converting {input_file} to mp3...")
        # Load the audio file
        audio = AudioSegment.from_file(input_file)

        # Export as mp3
        audio.export(output_file, format="mp3", bitrate="192k")
        
        print(f"Success! Converted {input_file} to {output_file}")
        return True
    except Exception as e:
        print(f"Error converting file: {e}")
        return False

def transcribe_audio(file_path, output_md_path, not_swedish=False):
    print("Loading model...")
    device, compute_type = _select_device()
    print(f"Using device={device}, compute_type={compute_type}")

    model_id = NON_SWEDISH_MODEL_ID if not_swedish else SWEDISH_MODEL_ID
    model = WhisperModel(model_id, device=device, compute_type=compute_type, download_root="cache")

    print(f"Transcribing {file_path}...")
    timebefore = datetime.datetime.now()

    segments, info = model.transcribe(
        file_path,
        task="transcribe",
        language=None if not_swedish else "sv",
        beam_size=5,
    )
    # segments is a lazy generator; transcription happens while iterating.
    transcription_text = " ".join(seg.text.strip() for seg in segments).strip()

    print("Detected language: ", info.language)
    print("Time to transcribe: ", datetime.datetime.now() - timebefore)

    if output_md_path:
        with open(output_md_path, "w", encoding="utf-8") as f:
            f.write(transcription_text)
        print(f"Transcription saved to {output_md_path}")
        
    return transcription_text

def main():
    parser = argparse.ArgumentParser(description="Convert an audio file to mp3 and transcribe it.")
    parser.add_argument("input_file", help="Path to the input audio file")
    parser.add_argument("--non-swedish", action="store_true", help="Indicates the sound file is not Swedish. Uses the faster-whisper large-v3 model.")
    args = parser.parse_args()

    input_file = args.input_file
    if not os.path.exists(input_file):
        print(f"Error: File {input_file} not found.")
        return

    base_name = os.path.splitext(os.path.basename(input_file))[0]
    mp3_file = f"{base_name}.mp3"
    md_file = f"{base_name}.md"

    # Convert to mp3 if it's not already an mp3
    if not input_file.lower().endswith(".mp3"):
        success = convert_to_mp3(input_file, mp3_file)
        if not success:
            return
        audio_to_transcribe = mp3_file
    else:
        audio_to_transcribe = input_file

    transcribe_audio(audio_to_transcribe, md_file, not_swedish=args.non_swedish)

if __name__ == "__main__":
    main()
