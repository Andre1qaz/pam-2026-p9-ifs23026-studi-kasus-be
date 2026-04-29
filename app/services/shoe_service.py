from app.extensions import SessionLocal
from app.models.shoe import Shoe
from app.models.chat_history import ChatHistory
from app.services.llm_service import generate_from_llm
from app.utils.parser import parse_llm_response

# ── Seed katalog sepatu ───────────────────────────────────────────────────────
SEED_SHOES = [
    {
        "name": "Nike Air Max 270",
        "brand": "Nike",
        "category": "casual",
        "price": 1899000,
        "description": (
            "Sepatu kasual ikonik dengan unit udara Max di tumit untuk kenyamanan "
            "seharian. Cocok untuk gaya urban dan aktivitas ringan. Tersedia dalam "
            "berbagai warna cerah dan netral."
        ),
    },
    {
        "name": "Adidas Ultraboost 22",
        "brand": "Adidas",
        "category": "running",
        "price": 2499000,
        "description": (
            "Sepatu lari premium dengan teknologi Boost yang memberikan energi "
            "balik luar biasa. Sol CONTINENTAL™ memberikan traksi optimal di "
            "berbagai permukaan. Ideal untuk pelari jarak menengah hingga jauh."
        ),
    },
    {
        "name": "Vans Old Skool",
        "brand": "Vans",
        "category": "casual",
        "price": 899000,
        "description": (
            "Sepatu klasik low-top dengan suede dan canvas. Ikonik dengan "
            "side stripe khas Vans. Sangat serbaguna, cocok dengan berbagai outfit "
            "kasual dan streetwear."
        ),
    },
    {
        "name": "New Balance 574",
        "brand": "New Balance",
        "category": "lifestyle",
        "price": 1299000,
        "description": (
            "Sneaker lifestyle legendaris dengan ENCAP midsole untuk dukungan "
            "dan daya tahan. Desain retro yang tetap relevan. Sangat nyaman "
            "untuk pemakaian sehari-hari."
        ),
    },
    {
        "name": "Converse Chuck Taylor All Star",
        "brand": "Converse",
        "category": "casual",
        "price": 749000,
        "description": (
            "Sepatu canvas ikonik yang tidak lekang oleh waktu. Tersedia dalam "
            "pilihan high-top dan low-top. Sempurna untuk tampilan santai dan "
            "ekspresi diri yang bebas."
        ),
    },
    {
        "name": "Skechers GO Walk Arch Fit",
        "brand": "Skechers",
        "category": "walking",
        "price": 899000,
        "description": (
            "Dirancang khusus untuk berjalan dengan dukungan lengkung kaki "
            "bersertifikasi APMA. Material mesh yang ringan dan bernapas. "
            "Ideal untuk lansia dan mereka yang banyak berjalan."
        ),
    },
    {
        "name": "Reebok Classic Leather",
        "brand": "Reebok",
        "category": "lifestyle",
        "price": 999000,
        "description": (
            "Sneaker kulit premium dengan desain minimalis dari tahun 80-an. "
            "Sol luar karet yang tahan lama. Cocok untuk tampilan smart casual "
            "dan gaya retro."
        ),
    },
    {
        "name": "Puma Speedcat OG",
        "brand": "Puma",
        "category": "casual",
        "price": 1199000,
        "description": (
            "Sepatu motorsport ikonik yang kini hadir sebagai fashion item. "
            "Profil rendah yang stylish dengan logo Puma yang mencolok. "
            "Pilihan terbaik untuk tampilan sporty sehari-hari."
        ),
    },
    {
        "name": "Asics Gel-Kayano 30",
        "brand": "Asics",
        "category": "running",
        "price": 2799000,
        "description": (
            "Sepatu lari stability premium dengan teknologi GEL™ dan FF BLAST™ PLUS. "
            "Dirancang untuk overpronator dan pelari dengan kebutuhan dukungan tinggi. "
            "Sangat direkomendasikan untuk marathon dan lari jarak jauh."
        ),
    },
    {
        "name": "Timberland Premium 6-Inch Boot",
        "brand": "Timberland",
        "category": "boots",
        "price": 3299000,
        "description": (
            "Boots ikonik tahan air dengan bahan kulit premium nubuck. "
            "Sol Lug yang kuat untuk medan outdoor. Sempurna untuk hiking "
            "ringan, musim hujan, dan tampilan rugged casual."
        ),
    },
]


def seed_shoes():
    """Sisipkan data sepatu awal jika tabel masih kosong."""
    session = SessionLocal()
    try:
        if session.query(Shoe).count() == 0:
            for s in SEED_SHOES:
                session.add(Shoe(**s))
            session.commit()
    finally:
        session.close()


# ── Katalog ───────────────────────────────────────────────────────────────────
def get_all_shoes(page: int = 1, per_page: int = 10,
                  category: str = None, search: str = None) -> dict:
    session = SessionLocal()
    try:
        query = session.query(Shoe)

        if category:
            query = query.filter(Shoe.category == category)
        if search:
            query = query.filter(
                Shoe.name.ilike(f"%{search}%") |
                Shoe.brand.ilike(f"%{search}%")
            )

        total = query.count()
        data  = (
            query
            .order_by(Shoe.id.asc())
            .offset((page - 1) * per_page)
            .limit(per_page)
            .all()
        )

        return {
            "page":        page,
            "per_page":    per_page,
            "total":       total,
            "total_pages": max(1, (total + per_page - 1) // per_page),
            "data": [_shoe_to_dict(s) for s in data],
        }
    finally:
        session.close()


def get_shoe_by_id(shoe_id: int):
    session = SessionLocal()
    try:
        shoe = session.query(Shoe).filter_by(id=shoe_id).first()
        return _shoe_to_dict(shoe) if shoe else None
    finally:
        session.close()


def _shoe_to_dict(shoe: Shoe) -> dict:
    return {
        "id":          shoe.id,
        "name":        shoe.name,
        "brand":       shoe.brand,
        "category":    shoe.category,
        "price":       shoe.price,
        "description": shoe.description,
        "created_at":  shoe.created_at.isoformat(),
    }


# ── AI Chat ───────────────────────────────────────────────────────────────────
def chat_with_ai(session_id: str, user_message: str) -> str:
    """
    Kirim pesan pengguna ke AI dengan konteks katalog sepatu.
    Simpan riwayat dan balasan ke database.
    """
    db = SessionLocal()
    try:
        # Ambil semua sepatu sebagai konteks
        shoes   = db.query(Shoe).all()
        catalog = "\n".join([
            f"- {s.name} ({s.brand}) | Kategori: {s.category} | "
            f"Harga: Rp{s.price:,.0f} | {s.description}"
            for s in shoes
        ])

        # Ambil riwayat percakapan sesi ini (maks 10 pesan terakhir)
        history = (
            db.query(ChatHistory)
            .filter_by(session_id=session_id)
            .order_by(ChatHistory.id.desc())
            .limit(10)
            .all()
        )
        history.reverse()
        history_text = "\n".join([
            f"{h.role.upper()}: {h.message}" for h in history
        ]) if history else "Belum ada percakapan sebelumnya."

        # Bangun prompt
        prompt = f"""
Kamu adalah "Sole AI", asisten cerdas yang ahli tentang sepatu. 
Tugasmu membantu pengguna memilih, membandingkan, dan mendapatkan informasi 
tentang sepatu berdasarkan katalog yang tersedia.

KATALOG SEPATU YANG TERSEDIA:
{catalog}

RIWAYAT PERCAKAPAN:
{history_text}

USER: {user_message}

Berikan jawaban yang:
1. Informatif dan spesifik berdasarkan katalog di atas.
2. Ramah, antusias, dan mudah dipahami dalam Bahasa Indonesia.
3. Jika merekomendasikan sepatu, sebutkan nama, brand, harga, dan alasannya.
4. Jika produk yang ditanya tidak ada di katalog, katakan jujur.
5. Maksimal 3 paragraf, padat dan to the point.
"""

        result   = generate_from_llm(prompt)
        ai_reply = parse_llm_response(result)

        # Simpan pesan user dan balasan AI ke DB
        db.add(ChatHistory(
            session_id=session_id, role="user", message=user_message
        ))
        db.add(ChatHistory(
            session_id=session_id, role="assistant", message=ai_reply
        ))
        db.commit()

        return ai_reply

    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()


def get_chat_history(session_id: str) -> list:
    db = SessionLocal()
    try:
        rows = (
            db.query(ChatHistory)
            .filter_by(session_id=session_id)
            .order_by(ChatHistory.id.asc())
            .all()
        )
        return [
            {
                "id":         r.id,
                "role":       r.role,
                "message":    r.message,
                "created_at": r.created_at.isoformat(),
            }
            for r in rows
        ]
    finally:
        db.close()


def clear_chat_history(session_id: str):
    db = SessionLocal()
    try:
        db.query(ChatHistory).filter_by(session_id=session_id).delete()
        db.commit()
    finally:
        db.close()
