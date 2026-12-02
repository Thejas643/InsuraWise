import google.generativeai as genai

genai.configure(api_key="AIzaSyBHl3haIlj3rVLIRtfQnPuaMH0raqU6p5Y")  # Replace with your actual Gemini API key

models = genai.list_models()
for model in models:
    print(model.name)
