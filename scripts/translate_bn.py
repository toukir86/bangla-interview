from pathlib import Path
import re

class Translator:
    """Offline NLLB-200 Bengali to English. Input is text, never audio."""
    def __init__(self, folder):
        from tokenizers import Tokenizer
        import ctranslate2
        self.tokenizer=Tokenizer.from_file(str(Path(folder)/'tokenizer.json'))
        self.engine=ctranslate2.Translator(str(folder),device='cpu',compute_type='int8',intra_threads=4)
    def translate(self,text):
        if not re.search('[অ-হড়ঢ়য়]',text) or '\ufffd' in text:
            return '', 'check Bengali source'
        output=[]
        flags=['verify text translation']
        for sentence in re.split(r'(?<=[।!?])\s*|(?<=\.)\s+',text.strip()):
            if not sentence.strip(): continue
            en,why=self._one(sentence)
            if not en: return '', why
            if re.search(r'(?:^|\s)(না|নাই|নেই|নয়|নয়)(?:[\s,।?!]|$)',sentence) and not re.search(r"\b(no|not|never|none|nothing|without)\b|n't",en,re.I):
                flags.append('check negation')
            digits=lambda s:re.findall(r'\d+',s.translate(str.maketrans('০১২৩৪৫৬৭৮৯','0123456789')))
            if digits(sentence)!=digits(en): flags.append('check changed numbers')
            output.append(en)
        return ' '.join(output), ' | '.join(dict.fromkeys(flags))

    def _one(self,text):
        tokens=self.tokenizer.encode(text,add_special_tokens=False).tokens
        if not tokens or len(tokens)>400 or any(t.startswith('<') and t.endswith('>') for t in tokens):
            return '', 'check source length or tokens'
        pred=self.engine.translate_batch([['ben_Beng',*tokens,'</s>']],target_prefix=[['eng_Latn']],
              beam_size=4,max_decoding_length=min(480,4*len(tokens)+24),no_repeat_ngram_size=4)[0].hypotheses[0]
        ids=[self.tokenizer.token_to_id(t) for t in pred[1:]]
        if None in ids: return '', 'unknown output token'
        value=self.tokenizer.decode(ids,skip_special_tokens=True).strip()
        if not re.search('[A-Za-z]',value) or re.search(r'(?i)subscribe to my channel|thanks for watching',value):
            return '', 'unreliable translation'
        return value,'verify text translation'
