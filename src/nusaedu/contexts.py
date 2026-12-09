"""Strictly disjoint entity, scenario, constitutional (TWK), and ASN rubric (TKP) pools per split."""

from __future__ import annotations

# Disjoint Indonesian person names per split (0 overlap)
SPLIT_NAMES: dict[str, list[str]] = {
    "train": [
        "Aditya", "Bintang", "Cahya", "Dimas", "Erlangga", "Farhan", "Galih", "Hendra",
        "Intan", "Joko", "Kartika", "Lestari", "Mahesa", "Nadia", "Oktavia", "Pratama",
        "Qori", "Raka", "Salsabila", "Taufik", "Utami", "Vina", "Wahyu", "Yusuf",
    ],
    "validation": [
        "Alif", "Bagas", "Citra", "Damar", "Eka", "Fajar", "Gita", "Haris",
        "Irma", "Johan", "Kezia", "Lutfi", "Mega", "Nanda", "Oscar", "Putri",
    ],
    "test": [
        "Arif", "Bayu", "Clara", "Dian", "Endah", "Fikri", "Guntur", "Hana",
        "Ilham", "Jihan", "Kurnia", "Laras", "Miko", "Novi", "Pramudya", "Rizky",
        "Sinta", "Teguh", "Vero", "Wulan",
    ],
}

# Disjoint Indonesian cities / regencies per split (0 overlap)
SPLIT_CITIES: dict[str, list[str]] = {
    "train": [
        "Bandung", "Semarang", "Surabaya", "Yogyakarta", "Malang", "Solo",
        "Medan", "Palembang", "Makassar", "Balikpapan", "Pontianak", "Denpasar",
    ],
    "validation": [
        "Bogor", "Cirebon", "Purwokerto", "Kediri", "Padang", "Manado",
    ],
    "test": [
        "Bekasi", "Tangerang", "Tasikmalaya", "Magelang", "Jember", "Mataram",
        "Banjarmasin", "Samarinda", "Pekanbaru", "Batam", "Lampung", "Ambon",
    ],
}

# Disjoint institutions / stores / cooperatives per split (0 overlap)
SPLIT_ORGS: dict[str, list[str]] = {
    "train": [
        "Toko Karya Mandiri", "Koperasi Sejahtera", "SMAN 3 Nusantara", "CV Mitra Niaga",
        "Warung Berkah", "Pustaka Cendekia", "Lab Terpadu Harapan", "UD Sinar Pagi",
    ],
    "validation": [
        "Kios Tunas Baru", "SMAN 7 Pelita", "Bimbel Aksara", "CV Surya Abadi",
    ],
    "test": [
        "Koperasi Dharma Bakti", "Bursa Niaga Khatulistiwa", "SMA Cakra Buana",
        "Sentra Logistik Maritim", "Lembaga Riset Pradana", "Klinik Pratama Sehat",
    ],
}

# Disjoint TWK constitutional & Pancasila rule banks per split
TWK_RULES: dict[str, list[dict[str, object]]] = {
    "train": [
        {
            "rule_id": "uud_pasal_1_3",
            "topic": "Pasal 1 ayat (3) UUD 1945 (Negara Hukum)",
            "stem_template": (
                "Seorang pejabat daerah di {city} menerbitkan surat keputusan pembatasan usaha tanpa dasar peraturan "
                "perundang-undangan yang sah dan menolak proses peradilan tata usaha negara. Tindakan tersebut paling "
                "bertentangan dengan prinsip konstitusional yang ditegaskan dalam..."
            ),
            "options": {
                "A": "Pasal 1 ayat (3) UUD 1945 bahwa Negara Indonesia adalah negara hukum",
                "B": "Pasal 18 ayat (1) UUD 1945 tentang pembagian wilayah provinsi",
                "C": "Pasal 25A UUD 1945 mengenai ciri nusantara negara kepulauan",
                "D": "Pasal 36A UUD 1945 tentang lambang negara Garuda Pancasila",
                "E": "Pasal 32 ayat (1) UUD 1945 tentang kebebasan memelihara budaya",
            },
            "correct": "A",
            "reason": "Pasal 1 ayat (3) UUD 1945 menegaskan Indonesia adalah negara hukum (rechtsstaat), sehingga setiap tindakan penyelenggara negara wajib berlandaskan hukum dan tunduk pada kontrol peradilan.",
            "keywords": ["Pasal 1 ayat (3)", "negara hukum", "peradilan"],
        },
        {
            "rule_id": "uud_pasal_33_3",
            "topic": "Pasal 33 ayat (3) UUD 1945 (Penguasaan Sumber Daya Alam)",
            "stem_template": (
                "Dalam rapat penyusunan tata kelola sumber daya mineral di {city}, pemerintah meninjau kontrak eksploitasi "
                "agar hasil tambang diprioritaskan bagi kemakmuran masyarakat luas serta tidak dimonopoli sepihak. "
                "Landasan konstitusional kebijakan tersebut adalah..."
            ),
            "options": {
                "A": "Pasal 27 ayat (2) UUD 1945 tentang hak atas penghidupan layak",
                "B": "Pasal 33 ayat (3) UUD 1945 mengenai bumi, air, dan kekayaan alam dikuasai negara untuk kemakmuran rakyat",
                "C": "Pasal 34 ayat (1) UUD 1945 mengenai fakir miskin dan anak terlantar",
                "D": "Pasal 23 ayat (1) UUD 1945 mengenai penetapan APBN setiap tahun",
                "E": "Pasal 30 ayat (1) UUD 1945 mengenai hak dan kewajiban bela negara",
            },
            "correct": "B",
            "reason": "Pasal 33 ayat (3) UUD 1945 menyatakan bumi dan air dan kekayaan alam yang terkandung di dalamnya dikuasai oleh negara dan dipergunakan untuk sebesar-besar kemakmuran rakyat.",
            "keywords": ["Pasal 33 ayat (3)", "kemakmuran rakyat"],
        },
        {
            "rule_id": "uud_pasal_23e_bpk",
            "topic": "Pasal 23E UUD 1945 (Kewenangan BPK)",
            "stem_template": (
                "Pemeriksaan eksternal terhadap pengelolaan dan tanggung jawab keuangan negara pada kementerian serta "
                "pemerintah daerah di {city} menghasilkan laporan resmi yang diserahkan kepada DPR, DPD, dan DPRD. "
                "Lembaga yang berwenang melakukan pemeriksaan tersebut menurut Pasal 23E UUD 1945 adalah..."
            ),
            "options": {
                "A": "Komisi Pemberantasan Korupsi (KPK)",
                "B": "Inspektorat Jenderal Kementerian Keuangan",
                "C": "Badan Pemeriksa Keuangan (BPK)",
                "D": "Otoritas Jasa Keuangan (OJK)",
                "E": "Mahkamah Agung (MA)",
            },
            "correct": "C",
            "reason": "Pasal 23E ayat (1) dan (2) UUD 1945 menetapkan Badan Pemeriksa Keuangan (BPK) sebagai lembaga bebas dan mandiri pemeriksa keuangan negara yang menyerahkan hasilnya kepada DPR, DPD, dan DPRD.",
            "keywords": ["Pasal 23E", "Badan Pemeriksa Keuangan", "BPK"],
        },
        {
            "rule_id": "uud_pasal_20a_dpr",
            "topic": "Pasal 20A UUD 1945 (Hak DPR: Interpelasi, Angket, Menyatakan Pendapat)",
            "stem_template": (
                "Dewan Perwakilan Rakyat melakukan penyelidikan resmi terhadap dugaan penyimpangan pelaksanaan undang-undang "
                "dalam kebijakan strategis nasional yang berdampak luas bagi masyarakat di {city}. Hak konstitusional DPR "
                "untuk melakukan penyelidikan tersebut adalah..."
            ),
            "options": {
                "A": "Hak inisiatif rancangan anggaran",
                "B": "Hak imunitas anggota dewan",
                "C": "Hak anggaran dan ratifikasi",
                "D": "Hak angket",
                "E": "Hak prerogatif legislasi",
            },
            "correct": "D",
            "reason": "Menurut Pasal 20A ayat (2) UUD 1945, DPR memiliki hak interpelasi (meminta keterangan), hak angket (penyelidikan atas pelaksanaan UU/kebijakan penting), dan hak menyatakan pendapat.",
            "keywords": ["Pasal 20A", "Hak angket"],
        },
        {
            "rule_id": "pancasila_sila1_3",
            "topic": "Pengamalan Sila Pertama & Ketiga Pancasila",
            "stem_template": (
                "Panitia kegiatan warga di {city} sengaja menjadwalkan kerja bakti lingkungan setelah waktu ibadah pagi "
                "selesai agar seluruh umat beragama dapat hadir menjaga kerukunan dan persatuan kampung. Sikap panitia "
                "tersebut memadukan pengamalan..."
            ),
            "options": {
                "A": "Sila pertama dan sila ketiga Pancasila",
                "B": "Sila kedua dan sila keempat Pancasila saja",
                "C": "Sila keempat dan sila kelima Pancasila saja",
                "D": "Sila ketiga dan sila keempat Pancasila saja",
                "E": "Sila kedua dan sila kelima Pancasila saja",
            },
            "correct": "A",
            "reason": "Menghormati kebebasan dan waktu ibadah pemeluk agama merupakan pengamalan Sila ke-1 (Ketuhanan Yang Maha Esa), sedangkan merawat kebersamaan lintas warga mewujudkan Sila ke-3 (Persatuan Indonesia).",
            "keywords": ["Sila", "pertama", "ketiga"],
        },
        {
            "rule_id": "sejarah_sumpah_pemuda",
            "topic": "Kongres Pemuda II & Sumpah Pemuda 1928",
            "stem_template": (
                "Dalam forum literasi sejarah di {org}, peserta menelaah ikrar Kongres Pemuda II tanggal 28 Oktober 1928 "
                "yang menyatukan organisasi kepemudaan kedaerahan ke dalam satu tanah air, satu bangsa, dan menjunjung "
                "bahasa persatuan. Tokoh perumus teks ikrar tersebut sekaligus tokoh Perhimpunan Indonesia adalah..."
            ),
            "options": {
                "A": "Soegondo Djojopoespito sebagai ketua kongres tanpa sekretaris",
                "B": "Mohammad Yamin sebagai sekretaris yang merumuskan teks ikrar",
                "C": "Douwes Dekker sebagai penggagas Indische Partij 1912",
                "D": "Dr. Sutomo sebagai pendiri Boedi Oetomo 1908",
                "E": "Ki Hajar Dewantara sebagai pendiri Taman Siswa 1922",
            },
            "correct": "B",
            "reason": "Kongres Pemuda II diketuai Soegondo Djojopoespito dengan Mohammad Yamin sebagai sekretaris yang merumuskan teks Sumpah Pemuda pada 28 Oktober 1928.",
            "keywords": ["Mohammad Yamin", "28 Oktober 1928", "Sumpah Pemuda"],
        },
        {
            "rule_id": "uud_pasal_28d_hukum",
            "topic": "Pasal 28D ayat (1) UUD 1945 (Kepastian Hukum yang Adil)",
            "stem_template": (
                "Dua warga negara di {city} menghadapi sengketa perdata serupa, namun instansi layanan memperlakukan "
                "prosedur pengaduan secara berbeda tanpa alasan hukum objektif. Prinsip hak asasi konstitusional yang "
                "dilanggar dalam kasus ini adalah..."
            ),
            "options": {
                "A": "Pasal 28A tentang hak mempertahankan hidup",
                "B": "Pasal 28B ayat (1) tentang hak membentuk keluarga",
                "C": "Pasal 28D ayat (1) tentang pengakuan, jaminan, perlindungan, dan kepastian hukum yang adil serta perlakuan sama",
                "D": "Pasal 28F tentang hak memperoleh informasi publik",
                "E": "Pasal 28H ayat (4) tentang hak milik pribadi",
            },
            "correct": "C",
            "reason": "Pasal 28D ayat (1) UUD 1945 menjamin setiap orang berhak atas pengakuan, jaminan, perlindungan, dan kepastian hukum yang adil serta perlakuan yang sama di hadapan hukum.",
            "keywords": ["Pasal 28D ayat (1)", "kepastian hukum", "perlakuan yang sama"],
        },
        {
            "rule_id": "uud_pasal_7_masa_jabatan",
            "topic": "Pasal 7 UUD 1945 (Pembatasan Masa Jabatan Presiden)",
            "stem_template": (
                "Pasca Perubahan Pertama UUD 1945 tahun 1999, masa jabatan Presiden dan Wakil Presiden dibatasi untuk "
                "mencegah pemusatan kekuasaan berkepanjangan. Ketentuan tepat pada Pasal 7 UUD 1945 menyatakan bahwa "
                "Presiden dan Wakil Presiden memegang jabatan selama..."
            ),
            "options": {
                "A": "Lima tahun dan dapat dipilih kembali tanpa batas periode",
                "B": "Empat tahun dan sesudahnya dapat dipilih kembali dalam jabatan sama hanya untuk satu kali masa jabatan",
                "C": "Lima tahun dan sesudahnya dapat dipilih kembali dalam jabatan yang sama hanya untuk satu kali masa jabatan",
                "D": "Lima tahun dan dapat dipilih kembali maksimal dua kali masa jabatan tambahan",
                "E": "Enam tahun untuk satu periode tanpa pemilihan ulang",
            },
            "correct": "C",
            "reason": "Pasal 7 UUD 1945 hasil Perubahan Pertama menyatakan Presiden dan Wakil Presiden memegang jabatan selama lima tahun (5 tahun) dan sesudahnya dapat dipilih kembali dalam jabatan yang sama, hanya untuk satu kali masa jabatan (maksimal 2 periode).",
            "keywords": ["Pasal 7", "lima tahun", "satu kali masa jabatan"],
        },
    ],
    "validation": [
        {
            "rule_id": "uud_pasal_31_pendidikan",
            "topic": "Pasal 31 ayat (4) UUD 1945 (Anggaran Pendidikan 20%)",
            "stem_template": (
                "Pemerintah daerah di {city} menyusun APBD tahun berjalan bersama DPRD dan wajib mematuhi batas minimal "
                "alokasi sektor pendidikan nasional sebagaimana diamanatkan Pasal 31 ayat (4) UUD 1945, yaitu sekurang-kurangnya..."
            ),
            "options": {
                "A": "10% dari APBN dan APBD",
                "B": "15% dari belanja pegawai daerah",
                "C": "20% dari APBN serta dari APBD",
                "D": "25% dari dana alokasi umum",
                "E": "30% dari pendapatan asli daerah",
            },
            "correct": "C",
            "reason": "Pasal 31 ayat (4) UUD 1945 mewajibkan negara memprioritaskan anggaran pendidikan sekurang-kurangnya 20% dari APBN dan APBD.",
            "keywords": ["Pasal 31 ayat (4)", "20%"],
        },
        {
            "rule_id": "uud_pasal_24b_ky",
            "topic": "Pasal 24B UUD 1945 (Komisi Yudisial)",
            "stem_template": (
                "Dalam sistem kekuasaan kehakiman Indonesia, lembaga mandiri yang berwenang mengusulkan pengangkatan hakim "
                "agung serta menjaga dan menegakkan kehormatan, keluhuran martabat, dan perilaku hakim menurut Pasal 24B "
                "UUD 1945 adalah..."
            ),
            "options": {
                "A": "Mahkamah Konstitusi",
                "B": "Komisi Yudisial",
                "C": "Ombudsman Republik Indonesia",
                "D": "Dewan Pertimbangan Presiden",
                "E": "Kejaksaan Agung",
            },
            "correct": "B",
            "reason": "Pasal 24B ayat (1) UUD 1945 memberikan kewenangan tersebut kepada Komisi Yudisial yang bersifat mandiri.",
            "keywords": ["Pasal 24B", "Komisi Yudisial"],
        },
    ],
    "test": [
        {
            "rule_id": "uud_pasal_24c_mk_vs_ma",
            "topic": "Pasal 24C vs Pasal 24A UUD 1945 (Kewenangan MK vs MA)",
            "stem_template": (
                "Sebuah asosiasi UMKM di {city} mengajukan permohonan uji materiil terhadap Peraturan Menteri yang dinilai "
                "bertentangan dengan Undang-Undang Cipta Kerja, sedangkan kelompok lain menguji Undang-Undang tersebut "
                "terhadap UUD 1945. Pembagian kewenangan peradilan yang tepat berdasarkan Pasal 24A dan Pasal 24C UUD 1945 adalah..."
            ),
            "options": {
                "A": "Keduanya diadili oleh Mahkamah Konstitusi pada tingkat pertama dan terakhir",
                "B": "Uji Peraturan Menteri terhadap UU menjadi wewenang Mahkamah Agung, sedangkan uji UU terhadap UUD 1945 wewenang Mahkamah Konstitusi",
                "C": "Uji Peraturan Menteri terhadap UU menjadi wewenang PTUN, sedangkan uji UU terhadap UUD 1945 wewenang MPR",
                "D": "Uji UU terhadap UUD 1945 wewenang Mahkamah Agung, sedangkan uji Peraturan Menteri wewenang Komisi Yudisial",
                "E": "Kedua permohonan terlebih dahulu wajib disahkan oleh DPR sebelum disidangkan Mahkamah Agung",
            },
            "correct": "B",
            "reason": "Pasal 24A ayat (1) UUD 1945 memberi kewenangan Mahkamah Agung menguji peraturan perundang-undangan di bawah undang-undang terhadap undang-undang, sedangkan Pasal 24C ayat (1) memberi kewenangan Mahkamah Konstitusi menguji undang-undang terhadap UUD 1945.",
            "keywords": ["Mahkamah Agung", "Mahkamah Konstitusi", "Pasal 24C"],
        },
        {
            "rule_id": "uud_pasal_22_perpu",
            "topic": "Pasal 22 UUD 1945 (Perpu dan Persetujuan DPR)",
            "stem_template": (
                "Menghadapi situasi krisis pangan mendadak di {city} dan seluruh wilayah nasional, Presiden menetapkan "
                "Peraturan Pemerintah Pengganti Undang-Undang (Perpu). Konsekuensi konstitusional yang tepat menurut "
                "Pasal 22 ayat (2) dan (3) UUD 1945 adalah..."
            ),
            "options": {
                "A": "Perpu berlaku permanen tanpa memerlukan pembahasan lembaga legislatif",
                "B": "Perpu harus memperoleh persetujuan DPD sebelum berlaku efektif",
                "C": "Perpu harus mendapat persetujuan DPR dalam persidangan yang berikut; jika ditolak DPR, Perpu itu harus dicabut",
                "D": "Perpu otomatis berubah menjadi Peraturan Presiden setelah 90 hari kalender",
                "E": "Perpu wajib diuji terlebih dahulu oleh Mahkamah Konstitusi sebelum ditandatangani Presiden",
            },
            "correct": "C",
            "reason": "Pasal 22 ayat (2) dan (3) UUD 1945 menyatakan Perpu harus mendapat persetujuan DPR dalam persidangan yang berikut, dan apabila tidak mendapat persetujuan maka Perpu tersebut harus dicabut.",
            "keywords": ["Pasal 22", "persetujuan DPR", "dicabut"],
        },
        {
            "rule_id": "uud_pasal_7a_7b_impeachment",
            "topic": "Pasal 7A & 7B UUD 1945 (Mekanisme Pemberhentian Presiden)",
            "stem_template": (
                "Dalam sistem ketatanegaraan pasca-amandemen UUD 1945, apabila DPR berpendapat bahwa Presiden telah "
                "melakukan pelanggaran hukum berat berupa pengkhianatan terhadap negara atau tindak pidana berat, "
                "alur konstitusional wajib sesuai Pasal 7B UUD 1945 sebelum MPR memutus adalah..."
            ),
            "options": {
                "A": "DPR langsung memberhentikan Presiden melalui sidang paripurna tanpa melibatkan lembaga yudikatif",
                "B": "DPR mengajukan permintaan kepada Mahkamah Konstitusi untuk memeriksa, mengadili, dan memutus pendapat DPR tersebut",
                "C": "Mahkamah Agung mengeluarkan fatwa pemberhentian lalu diserahkan kepada Komisi Yudisial",
                "D": "DPD menyelenggarakan referendum nasional bersama Komisi Pemilihan Umum",
                "E": "MPR langsung mencabut mandat Presiden cukup berdasarkan usulan satu fraksi DPR",
            },
            "correct": "B",
            "reason": "Pasal 7B ayat (1) UUD 1945 mewajibkan DPR mengajukan usul pemberhentian ke Mahkamah Konstitusi terlebih dahulu; MK wajib memeriksa, mengadili, dan memutus paling lama 90 hari sebelum MPR bersidang.",
            "keywords": ["Pasal 7B", "Mahkamah Konstitusi", "DPR"],
        },
        {
            "rule_id": "uu12_2011_hierarki",
            "topic": "UU No. 12 Tahun 2011 Pasal 7 (Tata Urutan Peraturan Perundang-undangan)",
            "stem_template": (
                "Tim penyusun regulasi di Pemerintah Provinsi yang berkedudukan di {city} menemukan bahwa ketentuan dalam "
                "Peraturan Daerah Provinsi bertentangan dengan Peraturan Presiden yang masih berlaku sah. Menurut asas "
                "lex superior derogat legi inferiori dan hierarki Pasal 7 ayat (1) UU No. 12 Tahun 2011..."
            ),
            "options": {
                "A": "Peraturan Daerah Provinsi lebih tinggi daripada Peraturan Presiden sehingga Perda tetap berlaku",
                "B": "Kedudukan Peraturan Daerah Provinsi dan Peraturan Presiden sejajar sehingga berlaku aturan terbaru",
                "C": "Peraturan Presiden kedudukannya berada di atas Peraturan Daerah Provinsi dalam tata urutan hierarki",
                "D": "Peraturan Daerah Kabupaten/Kota berada di atas Peraturan Presiden untuk urusan otonomi",
                "E": "Ketetapan MPR berada di bawah Undang-Undang namun di atas Peraturan Pemerintah",
            },
            "correct": "C",
            "reason": "Urutan Pasal 7 ayat (1) UU No. 12 Tahun 2011: (1) UUD 1945, (2) Ketetapan MPR, (3) UU/Perpu, (4) PP, (5) Peraturan Presiden (Perpres), (6) Perda Provinsi, (7) Perda Kab/Kota. Jadi Peraturan Presiden lebih tinggi daripada Perda Provinsi.",
            "keywords": ["UU No. 12 Tahun 2011", "Peraturan Presiden", "Perda Provinsi"],
        },
        {
            "rule_id": "pancasila_sila2_vs_sila5",
            "topic": "Pengamalan Sila ke-2 vs Sila ke-5 Pancasila",
            "stem_template": (
                "Sebuah puskesmas layanan terpadu di {city} membuka jalur antrean ramah disabilitas dan menolak praktik "
                "diskriminasi status sosial sambil memperlakukan setiap pasien secara bermartabat sesuai hak asasi manusia. "
                "Nilai dasar yang paling langsung tercermin pada penghormatan martabat dan kesetaraan derajat manusia itu adalah..."
            ),
            "options": {
                "A": "Sila Kedua Pancasila (Kemanusiaan yang Adil dan Beradab)",
                "B": "Sila Pertama Pancasila (Ketuhanan Yang Maha Esa)",
                "C": "Sila Keempat Pancasila tentang perwakilan parlemen",
                "D": "Asas sentralisasi administrasi pemerintahan pusat",
                "E": "Doktrin politik luar negeri bebas aktif",
            },
            "correct": "A",
            "reason": "Pengakuan persamaan derajat, penghormatan martabat kemanusiaan, serta sikap anti-diskriminasi terhadap sesama manusia merupakan inti pengamalan Sila Kedua Pancasila (Kemanusiaan yang Adil dan Beradab).",
            "keywords": ["Sila Kedua", "martabat", "persamaan derajat"],
        },
    ],
}

# Disjoint TKP public service rubric scenarios per split
TKP_SCENARIOS: dict[str, list[dict[str, object]]] = {
    "train": [
        {
            "aspect": "Pelayanan Publik",
            "scenario": (
                "{name}, petugas loket layanan kependudukan di {city}, menerima pemohon lansia yang berkas fotokopi KTP-nya "
                "kurang satu lembar padahal antrean loket sudah panjang dan pemohon tampak kelelahan."
            ),
            "options": {
                "A": "Membantu mengarahkan pemohon duduk sebentar, memverifikasi kelayakan berkas digital atau membantu pencetakan salinan sesuai SOP tanpa mendiskriminasi antrean",
                "B": "Meminta pemohon keluar antrean dan kembali besok setelah fotokopi lengkap tanpa memberi solusi",
                "C": "Langsung meloloskan berkas meskipun syarat wajib belum diverifikasi demi mempercepat antrean",
                "D": "Menyuruh pemohon meminta bantuan pengunjung lain di luar gedung kantor",
                "E": "Menunda pelayanan loket selama satu jam untuk mencari mesin fotokopi pribadi",
            },
            "scores": {"A": 5, "C": 2, "E": 3, "D": 2, "B": 1},
            "reason": "Aspek Pelayanan Publik memprioritaskan sikap responsif, empatik, solutif, namun tetap patuh pada prosedur/SOP dan adil bagi antrean.",
        },
        {
            "aspect": "Profesionalisme & Anti-Gratifikasi",
            "scenario": (
                "Saat mengaudit laporan bantuan UMKM di {org}, {name} ditawari bingkisan bernilai uang oleh rekanan "
                "agar proses pencairan berkasnya didahulukan dibanding pemohon lain."
            ),
            "options": {
                "A": "Menerima bingkisan sebagai tanda terima kasih namun tetap menilai berkas apa adanya",
                "B": "Menolak secara santun dan tegas sesuai kode etik ASN, tetap memproses berkas berdasarkan urutan antrean objektif, serta melaporkan upaya gratifikasi sesuai mekanisme instansi",
                "C": "Mengembalikan bingkisan secara diam-diam tanpa mencatat atau menegur agar hubungan tetap baik",
                "D": "Menyarankan rekanan menitipkan bingkisan melalui pegawai honorer lain",
                "E": "Membiarkan berkas rekanan tertunda paling belakang sebagai bentuk hukuman pribadi",
            },
            "scores": {"B": 5, "C": 3, "E": 2, "A": 1, "D": 1},
            "reason": "Aspek Profesionalisme ASN menuntut integritas penuh: menolak gratifikasi secara sopan tapi tegas, menjaga objektivitas antrean, dan melaporkannya sesuai aturan.",
        },
        {
            "aspect": "Teknologi Informasi & Komunikasi (TIK)",
            "scenario": (
                "Instansi tempat {name} bekerja di {city} menerapkan sistem pelaporan elektronik baru, sementara dua rekan "
                "senior kesulitan mengoperasikan fitur unggah lampiran hingga menumpuk pekerjaan tim."
            ),
            "options": {
                "A": "Menyusun panduan ringkas bergambar langkah demi langkah dan meluangkan waktu membimbing rekan senior hingga mahir menginput sendiri",
                "B": "Mengambil alih seluruh akun dan kata sandi rekan senior agar pekerjaan cepat selesai",
                "C": "Mengeluhkan lambatnya kinerja rekan senior dalam rapat terbuka divisi",
                "D": "Mengusulkan kembali ke sistem kertas manual agar semua pegawai nyaman",
                "E": "Membiarkan rekan senior belajar sendiri dari buku pedoman teknis setebal 200 halaman",
            },
            "scores": {"A": 5, "E": 3, "C": 2, "D": 2, "B": 1},
            "reason": "Aspek TIK dan Jejaring Kerja menilai kemauan berbagi pengetahuan teknologi secara aman (tidak berbagi password) dan memberdayakan tim beradaptasi.",
        },
        {
            "aspect": "Sosial Budaya & Anti-Radikalisme",
            "scenario": (
                "Di grup pesan internal unit kerja {city}, muncul kiriman artikel provokatif yang mendiskreditkan kelompok "
                "adat tertentu dan mengajak boikot pelayanan publik terhadap warga pendatang."
            ),
            "options": {
                "A": "Diam saja agar tidak memicu perdebatan di grup kantor",
                "B": "Menimpali dengan komentar balasan bernada emosi serupa",
                "C": "Mengingatkan secara santun dan objektif tentang netralitas ASN serta kewajiban melayani seluruh warga tanpa diskriminasi, lalu melaporkannya kepada atasan/pejabat berwenang jika berulang",
                "D": "Meneruskan pesan tersebut ke grup alumni untuk menanyakan kebenarannya",
                "E": "Langsung keluar dari grup kerja dan memblokir seluruh kontak rekan kantor",
            },
            "scores": {"C": 5, "A": 3, "D": 2, "E": 2, "B": 1},
            "reason": "Aspek Anti-Radikalisme dan Sosial Budaya mengutamakan sikap tenang, tegas menolak ujaran diskriminatif/eksklusif, menjaga persatuan, dan menempuh jalur pembinaan berwenang.",
        },
    ],
    "validation": [
        {
            "aspect": "Jejaring Kerja",
            "scenario": (
                "{name} ditunjuk memimpin koordinasi lintas seksi untuk percepatan arsip layanan di {city}, namun dua seksi "
                "memiliki format pencatatan berbeda sehingga sering terjadi selisih data."
            ),
            "options": {
                "A": "Menginisiasi pertemuan sinkronisasi format standar bersama perwakilan kedua seksi dan menyepakati jadwal validasi berkala",
                "B": "Memaksa seluruh seksi memakai format pribadi tanpa mendengarkan kendala lapangan",
                "C": "Mengerjakan konversi data sendirian setiap akhir pekan tanpa koordinasi",
                "D": "Melaporkan keterlambatan seksi lain ke inspektorat tanpa komunikasi awal",
                "E": "Menunggu instruksi kepala dinas selama beberapa bulan sebelum bertindak",
            },
            "scores": {"A": 5, "C": 3, "E": 2, "B": 2, "D": 1},
            "reason": "Jejaring Kerja efektif mengedepankan kolaborasi, musyawarah penyelarasan standar, dan komunikasi konstruktif lintas unit.",
        },
    ],
    "test": [
        {
            "aspect": "Pelayanan Publik & Empati RSUD",
            "scenario": (
                "Saat bertugas di meja pengaduan rumah sakit daerah di {city}, {name} menghadapi keluarga pasien yang panik "
                "karena sistem rujukan daring mengalami gangguan sinkronisasi sehingga klaim penjaminan tertunda."
            ),
            "options": {
                "A": "Menenangkan keluarga pasien dengan bahasa empatik, mencatat nomor rujukan untuk koordinasi cepat dengan unit IT/penjaminan sesuai jalur darurat SOP, serta memberi kepastian estimasi waktu tindak lanjut",
                "B": "Menyampaikan bahwa gangguan server bukan tanggung jawab loket pengaduan dan meminta keluarga menunggu tanpa batas waktu",
                "C": "Meminta keluarga pasien membayar tunai penuh terlebih dahulu tanpa memeriksa prosedur darurat penjaminan",
                "D": "Menyalahkan pihak pengembang aplikasi pusat di hadapan pengunjung lain",
                "E": "Menyarankan keluarga pasien datang kembali tiga hari lagi ketika sistem mungkin pulih",
            },
            "scores": {"A": 5, "C": 2, "B": 2, "D": 1, "E": 1},
            "reason": "Pelayanan Publik terbaik memadukan empati, komunikasi menenangkan, koordinasi lintas unit berbasis SOP darurat, dan kepastian layanan.",
        },
        {
            "aspect": "Profesionalisme Pengadaan e-Katalog",
            "scenario": (
                "Sebagai anggota tim pengadaan barang elektronik di {city}, {name} menemukan spesifikasi teknis draf lelang "
                "ternyata hanya mengarah pada satu merek distributor milik kerabat pejabat setempat."
            ),
            "options": {
                "A": "Mengusulkan revisi spesifikasi agar berbasis kinerja/standar teknis netral dan terbuka sesuai prinsip persaingan sehat e-katalog, serta mendokumentasikan catatan keberatan secara resmi",
                "B": "Menyetujui draf apa adanya karena telah disusun oleh pejabat senior",
                "C": "Mengundurkan diri mendadak dari kepanitiaan tanpa menjelaskan temuan potensi konflik kepentingan",
                "D": "Menghubungi distributor tersebut untuk meminta potongan harga pribadi bagi instansi",
                "E": "Membocorkan dokumen draf pengadaan kepada media sosial sebelum rapat evaluasi internal",
            },
            "scores": {"A": 5, "C": 3, "B": 1, "D": 1, "E": 2},
            "reason": "Profesionalisme pengadaan ASN menuntut akuntabilitas, pencegahan konflik kepentingan, penyusunan spesifikasi netral berbasis standar teknis, dan dokumentasi resmi.",
        },
        {
            "aspect": "TIK & Keamanan Data SPBE",
            "scenario": (
                "Operator sistem layanan terpadu di {city} mendapati lampiran dokumen berisi data pribadi warga tidak sengaja "
                "terindeks pada tautan unduhan publik portal pemerintah."
            ),
            "options": {
                "A": "Segera berkoordinasi menutup akses tautan publik yang terpapar, mengamankan log insiden, melaporkan ke tim CSIRT/keamanan informasi instansi, dan mengevaluasi izin folder sesuai prinsip perlindungan data pribadi",
                "B": "Menghapus berkas diam-diam tanpa melaporkan insiden agar unit kerja tidak mendapat teguran",
                "C": "Membiarkan tautan tersebut karena hanya berisi data administrasi tahun lalu",
                "D": "Mengunggah pengumuman berisi daftar nama warga terdampak secara terbuka agar mengecek sendiri",
                "E": "Menunggu rapat evaluasi triwulanan bulan depan sebelum mengubah pengaturan akses",
            },
            "scores": {"A": 5, "B": 2, "E": 2, "C": 1, "D": 1},
            "reason": "Aspek TIK dan kepatuhan UU PDP menuntut mitigasi cepat penutupan kebocoran, eskalasi resmi ke CSIRT/atasan, dan perbaikan kontrol akses tanpa menyembunyikan insiden.",
        },
        {
            "aspect": "Sosial Budaya & Fasilitasi Desa Terpencil",
            "scenario": (
                "{name} ditugaskan memfasilitasi sosialisasi program literasi digital desa di wilayah adat sekitar {city} "
                "yang sebagian besar warganya lebih fasih berbahasa daerah daripada istilah teknis berbahasa Inggris."
            ),
            "options": {
                "A": "Menggandeng tokoh masyarakat setempat, menerjemahkan materi dengan analogi keseharian berbahasa sederhana serta menghormati tata krama musyawarah desa",
                "B": "Tetap membacakan salindia presentasi berbahasa teknis agar standar materi pusat tidak berubah",
                "C": "Membatalkan sesi dialog warga dan cukup membagikan brosur cetak di balai desa",
                "D": "Mengkritik rendahnya penguasaan teknologi warga di forum pembukaan",
                "E": "Hanya mengundang peserta berusia di bawah 25 tahun agar diskusi berlangsung cepat",
            },
            "scores": {"A": 5, "C": 3, "B": 2, "E": 2, "D": 1},
            "reason": "Sosial Budaya dan Jejaring Kerja menekankan adaptasi komunikasi inklusif, penghormatan kearifan lokal, dan pelibatan tokoh masyarakat.",
        },
    ],
}
