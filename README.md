# Enterprise Security Audit RAG Agent

ChromaDB vektor veritabani, Gemini Embedding ve LangGraph kullanilarak gelistirilmis; PDF formatindaki siber guvenlik prosedur ve standartlarini kaynak gostererek denetleyen kalici hafizali RAG ajani.

## Ozellikler
- PDF dokuman yukleme ve parcalama (Chunking)
- Kalici ChromaDB vektor depolama
- Kaynak dosya ve sayfa numarasi referansli (halusinasyonsuz) denetim

## Kurulum
1. pip install -r requirements.txt
2. .env dosyasina GOOGLE_API_KEY ekleyin.
3. PDF dosyalarinizi dokumanlar/ klasorune koyup python pdf_denetim_ajani.py calistirin.
