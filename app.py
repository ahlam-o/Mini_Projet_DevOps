import csv
import os
from flask import Flask, request, render_template_string, redirect, url_for

app = Flask(__name__)
app.config["CSV_FILE"] = "contacts.csv"
FIELDNAMES = ["id", "nom", "prenom", "telephone", "email"]

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Annuaire de Contacts</title>
    <style>
        :root {
            --bg: #f1f5f9;
            --surface: #ffffff;
            --surface-alt: #f8fafc;
            --text: #0f172a;
            --text-muted: #64748b;
            --border: #e2e8f0;
            --primary: #2563eb;
            --primary-hover: #1d4ed8;
            --primary-soft: #eff6ff;
            --danger: #dc2626;
            --danger-hover: #b91c1c;
            --danger-soft: #fef2f2;
            --radius: 12px;
            --shadow: 0 1px 3px rgba(15, 23, 42, 0.08), 0 4px 12px rgba(15, 23, 42, 0.04);
        }

        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }

        body {
            font-family: system-ui, -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
            background-color: var(--bg);
            color: var(--text);
            line-height: 1.5;
            min-height: 100vh;
            padding: 32px 16px;
        }

        .container {
            max-width: 960px;
            margin: 0 auto;
        }

        .header {
            background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
            color: #ffffff;
            padding: 28px 32px;
            border-radius: var(--radius);
            box-shadow: var(--shadow);
            margin-bottom: 24px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 16px;
            flex-wrap: wrap;
        }

        .header-title {
            display: flex;
            align-items: center;
            gap: 14px;
        }

        .header-icon {
            width: 44px;
            height: 44px;
            border-radius: 10px;
            background: rgba(59, 130, 246, 0.2);
            border: 1px solid rgba(96, 165, 250, 0.35);
            display: flex;
            align-items: center;
            justify-content: center;
            color: #93c5fd;
            flex-shrink: 0;
        }

        .header h1 {
            font-size: 1.5rem;
            font-weight: 700;
            letter-spacing: -0.02em;
        }

        .header p {
            color: #cbd5e1;
            font-size: 0.9rem;
            margin-top: 2px;
        }

        .badge {
            background: rgba(255, 255, 255, 0.12);
            border: 1px solid rgba(255, 255, 255, 0.2);
            color: #f8fafc;
            padding: 6px 14px;
            border-radius: 999px;
            font-size: 0.85rem;
            font-weight: 600;
        }

        .card {
            background: var(--surface);
            border: 1px solid var(--border);
            border-radius: var(--radius);
            box-shadow: var(--shadow);
            padding: 24px;
            margin-bottom: 24px;
        }

        .card-header {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 12px;
            margin-bottom: 18px;
            flex-wrap: wrap;
        }

        .card-title {
            font-size: 1.05rem;
            font-weight: 600;
            color: var(--text);
        }

        .form-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
            gap: 14px;
            align-items: end;
        }

        .field {
            display: flex;
            flex-direction: column;
            gap: 6px;
        }

        .field label {
            font-size: 0.8rem;
            font-weight: 600;
            color: var(--text-muted);
            text-transform: uppercase;
            letter-spacing: 0.03em;
        }

        input {
            width: 100%;
            padding: 10px 12px;
            border: 1px solid var(--border);
            border-radius: 8px;
            font-size: 0.95rem;
            color: var(--text);
            background: var(--surface-alt);
            transition: border-color 0.15s, box-shadow 0.15s, background-color 0.15s;
        }

        input:focus {
            outline: none;
            border-color: var(--primary);
            background: #ffffff;
            box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.15);
        }

        .btn {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            gap: 8px;
            padding: 10px 18px;
            border: none;
            border-radius: 8px;
            font-size: 0.92rem;
            font-weight: 600;
            cursor: pointer;
            transition: background-color 0.15s, transform 0.1s;
        }

        .btn:active {
            transform: translateY(1px);
        }

        .btn-primary {
            background: var(--primary);
            color: #ffffff;
            height: 41px;
        }

        .btn-primary:hover {
            background: var(--primary-hover);
        }

        .btn-danger {
            background: var(--danger-soft);
            color: var(--danger);
            border: 1px solid #fecaca;
            padding: 6px 12px;
            font-size: 0.82rem;
        }

        .btn-danger:hover {
            background: var(--danger);
            border-color: var(--danger);
            color: #ffffff;
        }

        .search-box {
            position: relative;
            width: 260px;
            max-width: 100%;
        }

        .search-box input {
            padding-left: 36px;
            font-size: 0.88rem;
            height: 38px;
        }

        .search-icon {
            position: absolute;
            left: 11px;
            top: 50%;
            transform: translateY(-50%);
            color: var(--text-muted);
            pointer-events: none;
        }

        .table-wrap {
            overflow-x: auto;
        }

        table {
            width: 100%;
            border-collapse: collapse;
        }

        th {
            text-align: left;
            font-size: 0.78rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            color: var(--text-muted);
            padding: 12px 14px;
            border-bottom: 1px solid var(--border);
            background: var(--surface-alt);
        }

        td {
            padding: 14px;
            border-bottom: 1px solid var(--border);
            font-size: 0.94rem;
            vertical-align: middle;
        }

        tbody tr:last-child td {
            border-bottom: none;
        }

        tbody tr:hover {
            background-color: var(--surface-alt);
        }

        .contact-name {
            display: flex;
            align-items: center;
            gap: 10px;
            font-weight: 600;
        }

        .avatar {
            width: 34px;
            height: 34px;
            border-radius: 50%;
            background: var(--primary-soft);
            color: var(--primary);
            font-size: 0.8rem;
            font-weight: 700;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            text-transform: uppercase;
            flex-shrink: 0;
        }

        .contact-link {
            color: var(--text);
            text-decoration: none;
        }

        .contact-link:hover {
            color: var(--primary);
            text-decoration: underline;
        }

        .empty-state {
            text-align: center;
            padding: 36px 16px;
            color: var(--text-muted);
            font-size: 0.95rem;
        }

        .delete-form {
            margin: 0;
        }

        @media (max-width: 640px) {
            .header {
                padding: 22px 20px;
            }
            .card {
                padding: 18px;
            }
            .search-box {
                width: 100%;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <header class="header">
            <div class="header-title">
                <div class="header-icon" aria-hidden="true">
                    <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                        <path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/>
                        <circle cx="9" cy="7" r="4"/>
                        <path d="M22 21v-2a4 4 0 0 0-3-3.87"/>
                        <path d="M16 3.13a4 4 0 0 1 0 7.75"/>
                    </svg>
                </div>
                <div>
                    <h1>Annuaire de Contacts</h1>
                    <p>Gestion centralisée avec persistance CSV</p>
                </div>
            </div>
            <span class="badge">{{ contacts|length }} contact{% if contacts|length > 1 %}s{% endif %}</span>
        </header>

        <section class="card">
            <div class="card-header">
                <h2 class="card-title">Ajouter un contact</h2>
            </div>
            <form action="/ajouter" method="POST" class="form-grid">
                <div class="field">
                    <label for="nom">Nom</label>
                    <input id="nom" type="text" name="nom" placeholder="Nom" required>
                </div>
                <div class="field">
                    <label for="prenom">Prénom</label>
                    <input id="prenom" type="text" name="prenom" placeholder="Prénom" required>
                </div>
                <div class="field">
                    <label for="telephone">Téléphone</label>
                    <input id="telephone" type="tel" name="telephone" placeholder="0550 00 00 00" required>
                </div>
                <div class="field">
                    <label for="email">Email</label>
                    <input id="email" type="email" name="email" placeholder="nom@exemple.dz" required>
                </div>
                <button type="submit" class="btn btn-primary">Ajouter</button>
            </form>
        </section>

        <section class="card">
            <div class="card-header">
                <h2 class="card-title">Liste des contacts</h2>
                <div class="search-box">
                    <svg class="search-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                        <circle cx="11" cy="11" r="8"/>
                        <path d="m21 21-4.3-4.3"/>
                    </svg>
                    <input type="search" id="searchInput" placeholder="Rechercher un contact..." aria-label="Rechercher un contact">
                </div>
            </div>

            <div class="table-wrap">
                {% if contacts %}
                <table id="contactsTable">
                    <thead>
                        <tr>
                            <th>Contact</th>
                            <th>Téléphone</th>
                            <th>Email</th>
                            <th>Action</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for contact in contacts %}
                        <tr class="contact-row">
                            <td>
                                <div class="contact-name">
                                    <span class="avatar">{{ contact.prenom[:1] }}{{ contact.nom[:1] }}</span>
                                    <span>{{ contact.nom }} {{ contact.prenom }}</span>
                                </div>
                            </td>
                            <td>
                                <a class="contact-link" href="tel:{{ contact.telephone }}">{{ contact.telephone }}</a>
                            </td>
                            <td>
                                <a class="contact-link" href="mailto:{{ contact.email }}">{{ contact.email }}</a>
                            </td>
                            <td>
                                <form action="/supprimer/{{ contact.id }}" method="POST" class="delete-form">
                                    <button type="submit" class="btn btn-danger">Supprimer</button>
                                </form>
                            </td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
                <p id="noResults" class="empty-state" style="display: none;">Aucun contact ne correspond à votre recherche.</p>
                {% else %}
                <p class="empty-state">Aucun contact enregistré pour le moment. Ajoutez-en un ci-dessus.</p>
                {% endif %}
            </div>
        </section>
    </div>

    <script>
        (function () {
            const input = document.getElementById("searchInput");
            const table = document.getElementById("contactsTable");
            const noResults = document.getElementById("noResults");
            if (!input || !table) return;

            input.addEventListener("input", function () {
                const query = input.value.trim().toLowerCase();
                const rows = table.querySelectorAll("tbody tr");
                let visibleCount = 0;

                rows.forEach(function (row) {
                    const match = row.textContent.toLowerCase().includes(query);
                    row.style.display = match ? "" : "none";
                    if (match) visibleCount++;
                });

                if (noResults) {
                    noResults.style.display = visibleCount === 0 ? "block" : "none";
                }
            });
        })();
    </script>
</body>
</html>
"""

def lire_contacts():
    fichier = app.config["CSV_FILE"]
    if not os.path.exists(fichier):
        return []
    with open(fichier, mode="r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        contacts = []
        for row in reader:
            row["id"] = int(row["id"])
            contacts.append(row)
        return contacts

def ecrire_contacts(contacts):
    fichier = app.config["CSV_FILE"]
    with open(fichier, mode="w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(contacts)

@app.route("/")
def index():
    contacts = lire_contacts()
    return render_template_string(HTML_TEMPLATE, contacts=contacts)

@app.route("/ajouter", methods=["POST"])
def ajouter_contact():
    nom = request.form.get("nom")
    prenom = request.form.get("prenom")
    telephone = request.form.get("telephone")
    email = request.form.get("email")

    if not nom or not prenom or not telephone or not email:
        return "Tous les champs sont obligatoires", 400

    contacts = lire_contacts()
    nouveau_id = max([c["id"] for c in contacts], default=0) + 1
    contacts.append({
        "id": nouveau_id,
        "nom": nom,
        "prenom": prenom,
        "telephone": telephone,
        "email": email
    })
    ecrire_contacts(contacts)
    return redirect(url_for("index"))

@app.route("/supprimer/<int:contact_id>", methods=["POST"])
def supprimer_contact(contact_id):
    contacts = lire_contacts()
    contacts = [c for c in contacts if c["id"] != contact_id]
    ecrire_contacts(contacts)
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
