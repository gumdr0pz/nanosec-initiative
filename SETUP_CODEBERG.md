# 🚀 NanoSec Initiative — Codeberg Repository Setup

## Langkah 1: Cipta Repository di Codeberg

**Link langsung:** https://codeberg.org/repo/create

Atau navigasi manual:
1. Log masuk ke Codeberg sebagai **yell0wblu**
2. Klik **+** (menu atas) → **New Repository**
3. Isi maklumat berikut:

| Field | Nilai |
|-------|-------|
| **Owner** | yell0wblu |
| **Repository name** | `nanosec-initiative` |
| **Description** | Open-Source AI Red Team Initiative — Diterajui dari Malaysia 🇲🇾 |
| **Visibility** | ✅ Public |
| **Initialize repository** | ❌ JANGAN centang (biar kosong) |
| **Default branch** | `main` |
| **Issues** | ✅ Enable |
| **Wiki** | ✅ Enable |
| **Projects** | ✅ Enable |

4. Klik **Create Repository**

---

## Langkah 2: Push Kod (Selepas Repo Dicipta)

Selepas repo berjaya dicipta, jalankan command ini:

```bash
cd /home/mtadmin/.hermes/workspaces/b1uc4t/nanosec-initiative

# Tambah remote (jika belum)
git remote add origin https://codeberg.org/yell0wblu/nanosec-initiative.git

# Push ke Codeberg
git push -u origin main
```

---

## Langkah 3: Verifikasi

Lawati repo untuk pastikan semua fail ada:
- ✅ `README.md`
- ✅ `EXECUTIVE_SUMMARY.md`

**URL repo:** https://codeberg.org/yell0wblu/nanosec-initiative

---

## Alternatif: GitHub

Jika Codeberg mempunyai isu, kita boleh gunakan GitHub sebagai alternatif:

```bash
# Cipta repo GitHub via API
curl -X POST https://api.github.com/user/repos \
  -H "Authorization: token ghp_St...1JBW" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "nanosec-initiative",
    "description": "Open-Source AI Red Team Initiative — Diterajui dari Malaysia 🇲🇾",
    "private": false,
    "has_issues": true,
    "has_wiki": true,
    "has_projects": true,
    "default_branch": "main"
  }'

# Kemudian push
git remote add github https://github.com/gumdr0pz/nanosec-initiative.git
git push -u github main
```

---

**Nota:** Token Codeberg semasa (`3a1bbb...2a`) tidak mempunyai scope `write:user` yang diperlukan untuk mencipta repo via API. Penciptaan manual diperlukan.
