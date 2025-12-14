#!/usr/bin/env python3
import os
import sys
import click
from pydub import AudioSegment
from pydub.silence import split_on_silence
from pydub.exceptions import CouldntDecodeError

@click.command()
@click.argument('input_path', type=click.Path(exists=True, dir_okay=False))
@click.option('--output-dir', '-o', type=click.Path(file_okay=False), default='chunks', help='Directory to save the chunks.')
@click.option('--min-silence-len', '-m', default=1000, help='Minimum length of silence to be used for splitting (in ms). Default: 1000ms.')
@click.option('--silence-thresh', '-t', default=-40, help='Silence threshold (in dBFS). Anything quieter than this will be considered silence. Default: -40dB.')
@click.option('--keep-silence', '-k', default=200, help='Amount of silence to leave at the beginning and end of each chunk (in ms). Default: 200ms.')
@click.option('--prefix', '-p', default='chunk', help='Prefix for output filenames.')
@click.option('--format', '-f', default='wav', help='Output format (wav, mp3, flac, etc). Default: wav.')
def chunk_audio(input_path, output_dir, min_silence_len, silence_thresh, keep_silence, prefix, format):
    """
    Splits an audio file into chunks based on silence.
    
    INPUT_PATH: Path to the input audio file.
    """
    click.echo(click.style(f"Analyzing {input_path}...", fg='cyan'))

    try:
        # Load audio file
        audio = AudioSegment.from_file(input_path)
    except CouldntDecodeError:
        click.echo(click.style("Error: Could not decode the audio file. Please ensure ffmpeg is installed and the file format is supported.", fg='red'))
        sys.exit(1)
    except Exception as e:
        click.echo(click.style(f"Error loading file: {e}", fg='red'))
        sys.exit(1)
        
    duration_sec = len(audio) / 1000.0
    click.echo(f"  Duration: {duration_sec:.2f} seconds")
    click.echo(f"  Channels: {audio.channels}")
    click.echo(f"  Frame Rate: {audio.frame_rate}Hz")
    click.echo(f"  Sample Width: {audio.sample_width} bytes")

    click.echo(click.style("\nDetecting silence and splitting...", fg='yellow'))
    
    try:
        chunks = split_on_silence(
            audio,
            min_silence_len=min_silence_len,
            silence_thresh=silence_thresh,
            keep_silence=keep_silence
        )
    except Exception as e:
        click.echo(click.style(f"Error during splitting: {e}", fg='red'))
        sys.exit(1)

    if not chunks:
        click.echo(click.style("No silence detected matching the criteria. Try adjusting threshold or minimum length.", fg='red'))
        return

    click.echo(click.style(f"Found {len(chunks)} chunks.", fg='green'))

    # Create output directory
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        click.echo(f"Created output directory: {output_dir}")

    # Export chunks
    click.echo("\nExporting chunks...")
    with click.progressbar(chunks, label='Saving files') as bar:
        for i, chunk in enumerate(bar):
            output_filename = f"{prefix}_{str(i+1).zfill(3)}.{format}"
            output_path = os.path.join(output_dir, output_filename)
            chunk.export(output_path, format=format)
            
    click.echo(click.style(f"\nSuccess! All chunks saved to '{os.path.abspath(output_dir)}'", fg='green', bold=True))

if __name__ == '__main__':
    chunk_audio()
