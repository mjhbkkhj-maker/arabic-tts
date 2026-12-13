import os
import wave
import io
from flask import Flask, request, Response
from google import genai
from google.genai import types

app = Flask(__name__)
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

def pcm_to_wav(pcm_data, sample_rate=24000):
    buf = io.BytesIO()
    with wave.open(buf, 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm_data)
    return buf.getvalue()

@app.route('/', methods=['GET', 'POST'])
@app.route('/tts', methods=['GET', 'POST'])
def tts():
    data = request.get_json(silent=True) or {}
    text = (
        request.args.get('text') or
        request.args.get('q') or
        request.form.get('text') or
        data.get('text') or
        data.get('input') or
        "أهلاً بكم في نشرة الأخبار"
    )

    prompt = f"اقرأ النص التالي بصوت مذيع أخبار عربي محترف، بنبرة فخمة وواضحة ومخارج حروف سليمة دون أي إضافات:\n{text}"

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_modalities=["AUDIO"],
            speech_config=types.SpeechConfig(
                voice_config=types.VoiceConfig(
                    prebuilt_voice_config=types.PrebuiltVoiceConfig(
                        voice_name="Charon"
                    )
                )
            )
        )
    )

    pcm_audio = response.candidates[0].content.parts[0].inline_data.data
    wav_audio = pcm_to_wav(pcm_audio)
    return Response(wav_audio, mimetype="audio/wav")

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))
