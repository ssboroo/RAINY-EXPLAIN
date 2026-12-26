## Info

This is a TTS model/library release of the Chimege Sonur screen reader. See for more information: https://sonur.chimege.com/

In total, there are 3 (`female1`, `female2`, `female3`) female and 3 male (`male1`, `male2`, `male3`) TTS voices.
TTS models are release as [ONNX](https://onnx.ai/) models which can run directly on Windows, Linux, MacOS, Android and iOS
if you have installed an ONNX runtime.

If you want to use these models on iOS as [CoreML](https://developer.apple.com/documentation/coreml) models, please use [onnx-coreml](https://github.com/onnx/onnx-coreml) to convert them.

Each voice contains 3 ONNX models, i.e. for `female2`:
* A model responsible for creating mel spectrogram from a text: `onnx_models/female2.onnx`
* A vocoder for creating audio from the mel spectrogram: `onnx_models/female2_vocoder.onnx`
* A smaller vocoder for using resource constrained devices like PC with Atom CPUs or mobile phones: `onnx_models/female2_vocoderv3.onnx`

For the voice `female1`, we provide also a special tiny model which can run even on embedded devices with single core CPUs: `female1_80.onnx` and `female1_80_vocoder.onnx`.

## Usage

We provide an example Python script which can run on Windows/Linux/MacOS. For Android and iOS,
consult the ONNX documentation how to install the ONNX runtime on those systems. 

First install Python 3.8 and then the ONNX runtime for Python: `pip3 install onnxruntime==1.12.0 wave`.

Now you can generate a wav file `output.wav`:
```
python tts_inference.py --voice female2 --text "Улаанбаатарт арван хоёр цаг болж байна."
```
Play now the `output.wav` file!

