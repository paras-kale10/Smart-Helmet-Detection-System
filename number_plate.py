import easyocr

reader = easyocr.Reader(['en'])

def read_plate(image):
    result = reader.readtext(image)
    text = " ".join([res[1] for res in result])
    return text.strip()
