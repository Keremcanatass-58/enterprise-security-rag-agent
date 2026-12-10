import os
import glob
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_chroma import Chroma
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from langchain_core.tools import tool
from langchain.agents import create_agent

load_dotenv()

DB_KLASORU = "./chroma_db"
DOKUMAN_KLASORU = "./dokumanlar"
embedding_modeli = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")

def vektor_veritabani_hazirla():
    # Eğer daha önce oluşturulmuş kalıcı veritabanı varsa tekrar API harcamadan yükle
    if os.path.exists(DB_KLASORU) and os.listdir(DB_KLASORU):
        print("Mevcut kalıcı vektör veritabanı diskten yükleniyor...")
        return Chroma(
            persist_directory=DB_KLASORU,
            embedding_function=embedding_modeli,
            collection_name="pdf_guvenlik_arsivi"
        )

    print("Yeni vektör veritabanı oluşturuluyor...")
    pdf_dosyalari = glob.glob(os.path.join(DOKUMAN_KLASORU, "*.pdf"))
    ham_dokumanlar = []

    if pdf_dosyalari:
        for pdf_yolu in pdf_dosyalari:
            print(f"Okunuyor: {pdf_yolu}")
            yukleyici = PyPDFLoader(pdf_yolu)
            ham_dokumanlar.extend(yukleyici.load())
    else:
        print("Klasörde PDF bulunamadı, varsayılan siber güvenlik denetim verisi yükleniyor...")
        ham_dokumanlar.append(Document(
            page_content=(
                "SİBER OLAY MÜDAHALE PROSEDÜRÜ (IR-2026): "
                "1. Fidye yazılımı (Ransomware) şüphesinde etkilenen istemcinin ağ kablosu çekilmeli veya switch portu kapatılmalıdır; cihaz kesinlikle yeniden başlatılmamalıdır (RAM analizi için). "
                "2. Active Directory üzerinde şüpheli Kerberoasting aktivitesi tespit edilirse KRBTGT parolası iki kez sıfırlanmalıdır. "
                "3. AI Ajan sistemlerinde anormal token tüketimi veya sistem istemi sızıntısı görüldüğünde API anahtarı derhal iptal (revoke) edilmelidir."
            ),
            metadata={"source": "varsayilan_ir_proseduru.pdf", "page": 1}
        ))

    bolucu = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=80)
    parcalar = bolucu.split_documents(ham_dokumanlar)

    return Chroma.from_documents(
        documents=parcalar,
        embedding=embedding_modeli,
        persist_directory=DB_KLASORU,
        collection_name="pdf_guvenlik_arsivi"
    )

vektor_db = vektor_veritabani_hazirla()

# Kaynak dosya adı ve sayfa numarası döndüren gelişmiş RAG aracı
@tool
def arsivde_ara(sorgu: str) -> str:
    """Yüklü teknik PDF dokümanlarında ve güvenlik prosedürlerinde kaynak göstererek arama yapar."""
    sonuclar = vektor_db.similarity_search(sorgu, k=3)
    if not sonuclar:
        return "İlgili dokümanlarda eşleşen kayıt bulunamadı."
    
    cikti = []
    for doc in sonuclar:
        kaynak = os.path.basename(doc.metadata.get("source", "Bilinmeyen Kaynak"))
        sayfa = doc.metadata.get("page", 0) + 1
        cikti.append(f"[Kaynak: {kaynak} | Sayfa: {sayfa}]\n{doc.page_content}")
    return "\n\n---\n\n".join(cikti)

llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")
denetim_ajani = create_agent(
    llm,
    tools=[arsivde_ara],
    system_prompt=(
        "Sen kıdemli bir Siber Güvenlik ve AI Denetim Ajanısın. "
        "Her soruda önce 'arsivde_ara' aracını çağır. Yanıtının sonunda mutlaka bilgiyi aldığın [Kaynak] ve [Sayfa] bilgisini belirt. "
        "Arşivde olmayan bir bilgi varsa uydurma."
    )
)

if __name__ == "__main__":
    soru = "Fidye yazılımı saldırısı şüphesinde cihaz yeniden başlatılmalı mı ve neden? Ayrıca AI sistemlerinde sızıntı olursa ne yapılmalı?"
    print("\nDenetim Ajanı çalışıyor...\n")
    sonuc = denetim_ajani.invoke({"messages": [("user", soru)]})
    icerik = sonuc["messages"][-1].content
    print(icerik[0]["text"] if isinstance(icerik, list) else icerik)