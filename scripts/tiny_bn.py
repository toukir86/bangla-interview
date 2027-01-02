import base64,json,subprocess,shutil
from pathlib import Path

def tiny_texts(clips,folder):
    node=shutil.which('node')
    if not node: raise RuntimeError('TinyASR requires Node.js on PATH')
    with subprocess.Popen([node,str(Path(__file__).with_name('tiny.cjs')),str(folder)],
                          stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
        try:
            for clip in clips:
                proc.stdin.write(base64.b64encode(clip.astype('<f4').tobytes())+b'\n')
                proc.stdin.flush()
                line=proc.stdout.readline()
                if not line: raise RuntimeError('TinyASR failed. Check the local runtime and model.')
                yield json.loads(line)
        finally:
            proc.stdin.close()
            if proc.wait(timeout=12): raise RuntimeError('TinyASR exited with an error')


def compare(source,alternate):
    import unicodedata as ud
    def normal(s):
        return ' '.join(''.join(c for c in ud.normalize('NFC',s.casefold()) if not ud.category(c).startswith('P')).split())
    if not normal(alternate): return 'TinyASR silent - check audio'
    if normal(source)!=normal(alternate): return 'ASR disagreement - replay turn'
    return 'ASR wording matches - still verify'
