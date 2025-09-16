from flask import Flask, request, jsonify, render_template, json, send_file
import os
import re
import pandas as pd
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from io import BytesIO
from datetime import date, datetime

app = Flask(__name__)
CORS(app)

UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///contrats.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ===================== MODELES =====================
class Contrat(db.Model):
    __tablename__ = 'contrat'
    id = db.Column(db.Integer, primary_key=True)
    numero_contrat = db.Column(db.String(100), unique=True, nullable=False)
    annee_mise_en_service = db.Column(db.String(4), nullable=True)
    adresse = db.Column(db.String(200), nullable=True)
    latitude = db.Column(db.String(50), nullable=True)
    longitude = db.Column(db.String(50), nullable=True)
    numero_compteur = db.Column(db.String(100), nullable=True)
    calibre = db.Column(db.String(50), nullable=True)
    code_logique = db.Column(db.String(100), nullable=True)
    puissance_installee = db.Column(db.String(100), nullable=True)
    date_resiliation = db.Column(db.Date, nullable=True)
    numero_compteur_resiliation = db.Column(db.String(100), nullable=True)
    index_arret = db.Column(db.Float, nullable=True)

    consommations = db.relationship("Consommation", backref="contrat", cascade="all, delete-orphan")


class Consommation(db.Model):
    __tablename__ = 'consommation'
    id = db.Column(db.Integer, primary_key=True)
    contrat_id = db.Column(db.Integer, db.ForeignKey('contrat.id'), nullable=False)
    mois = db.Column(db.String(2), nullable=False)   # '01' à '12'
    annee = db.Column(db.String(4), nullable=False)  # '2023'
    valeur = db.Column(db.Float, nullable=False)     # Consommation en kWh


# ===================== ROUTES =====================
@app.route('/')
def home():
    return render_template('home.html')


@app.route('/saisie', methods=['POST'])
def saisie():
    try:
        contrat = request.form['numero_contrat']
        annee_mise_en_service = request.form.get('Annee_mise_en_service', '')
        adresse = request.form.get('adresse', '')
        latitude = request.form.get('latitude', '')
        longitude = request.form.get('longitude', '')
        compteur = request.form.get('numero_compteur', '')
        calibre = request.form.get('calibre', '')
        code_logique = request.form.get('code_logique', '')
        puissance = request.form.get('puissance_installee', '')

        # Vérifier si le contrat existe déjà
        existant = Contrat.query.filter_by(numero_contrat=contrat).first()
        if existant:
            return jsonify({"message": "⚠️ Ce contrat existe déjà"}), 400

        nouveau_contrat = Contrat(
            numero_contrat=contrat,
            annee_mise_en_service=annee_mise_en_service,
            adresse=adresse,
            latitude=latitude,
            longitude=longitude,
            numero_compteur=compteur,
            calibre=calibre,
            code_logique=code_logique,
            puissance_installee=puissance,
        )

        db.session.add(nouveau_contrat)
        db.session.commit()
        return jsonify({"message": "✅ Contrat enregistré avec succès !"})

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500
    

@app.route("/resiliation", methods=["POST"])
def resiliation():
    try:
        fichier = request.files["fichier_excel"]
        if not fichier.filename.endswith(".xlsx"):
            return "Format de fichier non pris en charge", 400

        chemin = os.path.join(UPLOAD_FOLDER, fichier.filename)
        fichier.save(chemin)

        # Lecture du fichier
        df = pd.read_excel(chemin, dtype={"N° contrat": str})

        colonnes_attendues = ["N° contrat", "Date de résiliation", "Numéro compteur", "Index arrêt"]
        if not all(col in df.columns for col in colonnes_attendues):
            return f"Le fichier doit contenir les colonnes {colonnes_attendues}", 400

        # Mise à jour des contrats
        for _, ligne in df.iterrows():
            numero_contrat = str(ligne["N° contrat"]).strip()
            contrat = Contrat.query.filter_by(numero_contrat=numero_contrat).first()
            if not contrat:
                continue

            date_val = ligne["Date de résiliation"]
            if pd.notna(date_val):
                if isinstance(date_val, (datetime, pd.Timestamp)):
                    contrat.date_resiliation = date_val.date()
                else:
                    try:
                        contrat.date_resiliation = datetime.strptime(str(date_val), "%d/%m/%Y").date()
                    except:
                        contrat.date_resiliation = None

            contrat.numero_compteur_resiliation = str(ligne["Numéro compteur"]) if pd.notna(ligne["Numéro compteur"]) else None
            try:
                contrat.index_arret = float(ligne["Index arrêt"])
            except:
                contrat.index_arret = None

        db.session.commit()

        return jsonify({"message": "✅ Résiliations importées avec succès !"})

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


@app.route('/contrats', methods=['GET'])
def get_contrats():
    try:
        contrats = Contrat.query.all()
        resultats = []
        for c in contrats:
            resultats.append({
                "id": c.id,
                "numero_contrat": c.numero_contrat,
                "annee_mise_en_service": c.annee_mise_en_service,
                "adresse": c.adresse,
                "latitude": c.latitude,
                "longitude": c.longitude,
                "numero_compteur": c.numero_compteur,
                "calibre": c.calibre,
                "code_logique": c.code_logique,
                "puissance_installee": c.puissance_installee,
            })
        return jsonify(resultats)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/facture', methods=['POST'])
def importer_facture():
    fichier = request.files['fichier_excel']
    if not fichier.filename.endswith('.xlsx'):
        return "Format de fichier non pris en charge", 400

    chemin = os.path.join(UPLOAD_FOLDER, fichier.filename)
    fichier.save(chemin)

    df = pd.read_excel(chemin, dtype={"Contrat": str})
    if "Contrat" not in df.columns:
        return "La colonne 'Contrat' est manquante dans le fichier Excel", 400

    colonnes_vol = [col for col in df.columns if re.match(r'^Vol \d{2}-\d{4}$', str(col).strip())]

    resultats = []
    for _, ligne in df.iterrows():
        numero_contrat = str(ligne['Contrat']).strip()
        contrat = Contrat.query.filter_by(numero_contrat=numero_contrat).first()
        if not contrat:
            continue

        ligne_resultat = {'Contrat': numero_contrat, 'consommations': []}
        for col in colonnes_vol:
            mois_str, annee_str = col.replace("Vol ", "").split("-")
            valeur = ligne[col]
            if pd.notna(valeur):
                try:
                    valeur_float = float(valeur)
                except:
                    continue

                consommation_existante = Consommation.query.filter_by(
                    contrat_id=contrat.id,
                    mois=str(int(mois_str)).zfill(2),
                    annee=str(annee_str)
                ).first()

                if consommation_existante:
                    consommation_existante.valeur = valeur_float
                else:
                    consommation = Consommation(
                        contrat_id=contrat.id,
                        mois=str(int(mois_str)).zfill(2),
                        annee=str(annee_str),
                        valeur=valeur_float
                    )
                    db.session.add(consommation)

                ligne_resultat['consommations'].append({
                    'mois': mois_str,
                    'annee': annee_str,
                    'valeur': valeur_float
                })

        if ligne_resultat['consommations']:
            resultats.append(ligne_resultat)

    db.session.commit()
    return app.response_class(
        response=json.dumps({"message": "Facture importée avec succès !"}, ensure_ascii=False),
        mimetype='application/json'
    )


from datetime import date, datetime

@app.route("/visualisation", methods=["GET"])
def visualisation():
    try:
        contrat_filter = request.args.get("contrat")   # ex: 12345
        mois_filter = request.args.get("mois")         # ex: "01"
        periode_filter = request.args.get("periode")   # ex: "2024-01"

        query = db.session.query(
            Consommation.id,
            Contrat.numero_contrat,
            Consommation.mois,
            Consommation.annee,
            Consommation.valeur,
            Contrat.date_resiliation
        ).join(Contrat, Consommation.contrat_id == Contrat.id)

        # filtre par contrat
        if contrat_filter:
            query = query.filter(Contrat.numero_contrat == contrat_filter)

        # filtre par mois (toutes les années)
        if mois_filter:
            query = query.filter(Consommation.mois == mois_filter)

        # filtre par période précise (année + mois)
        if periode_filter:
            try:
                annee, mois = periode_filter.split("-")
                query = query.filter(
                    Consommation.annee == annee,
                    Consommation.mois == mois
                )
            except ValueError:
                return jsonify({"error": "Format de période invalide, utilisez YYYY-MM"}), 400

        consos = query.all()
        data = []

        for c in consos:
            # Construire une date de consommation (YYYY-MM-01)
            conso_date = date(int(c.annee), int(c.mois), 1)

            # Déterminer l'état du contrat
            if c.date_resiliation:
                if conso_date <= c.date_resiliation.replace(day=1):
                    etat = "En service"
                else:
                    etat = "Résilié"
            else:
                etat = "En service"

            data.append({
                "id": c.id,
                "contrat": c.numero_contrat,
                "mois": c.mois,
                "annee": c.annee,
                "consommation": c.valeur,
                "etat_contrat": etat
            })

        return jsonify(data)

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/analyse", methods=["POST"])
def analyse():
    try:
        data = request.get_json()
        mode_analyse = data.get("mode_analyse")
        contrat_num = data.get("contrat")
        type_periode = data.get("type_periode")
        seuil = float(data.get("seuil", 0))
        nb_annees = int(data.get("nb_annees", 1))
        periode = data.get("periode")

        if not type_periode or not periode:
            return jsonify({"error": "Paramètres manquants (type_periode ou periode)"}), 400

        if type_periode == "mensuelle":
            try:
                annee_analyse, mois_analyse = map(int, periode.split("-"))
            except Exception:
                return jsonify({"error": "Format attendu pour période mensuelle : YYYY-MM"}), 400
        else:
            try:
                annee_analyse = int(periode)
                mois_analyse = None
            except Exception:
                return jsonify({"error": "Format attendu pour période annuelle : YYYY"}), 400

        consos = db.session.query(
            Consommation.id,
            Contrat.numero_contrat,
            Consommation.mois,
            Consommation.annee,
            Consommation.valeur
        ).join(Contrat, Consommation.contrat_id == Contrat.id).all()

        df = pd.DataFrame([{
            "contrat": c.numero_contrat,
            "mois": int(c.mois),
            "annee": int(c.annee),
            "consommation": float(c.valeur)
        } for c in consos])

        if df.empty:
            return jsonify({"error": "Aucune consommation trouvée"}), 404

        # Filtrer sur un contrat spécifique si demandé
        if mode_analyse == "par_contrat" and contrat_num:
            df = df[df["contrat"] == contrat_num]
            if df.empty:
                return jsonify({"error": f"Aucune consommation trouvée pour le contrat {contrat_num}"}), 404

        def get_statut(conso_2025, valeurs_prec):
            moyenne_prec = sum(valeurs_prec) / len(valeurs_prec) if valeurs_prec else 0
            variation = ((conso_2025 - moyenne_prec) / moyenne_prec * 100) if moyenne_prec != 0 else 0
            statut = "Conforme" if abs(variation) <= seuil else "Non conforme"
            return moyenne_prec, variation, statut

        final_data = []

        if type_periode == "mensuelle":
            df_cible = df[(df["mois"] == mois_analyse) & (df["annee"] == annee_analyse)]
            for contrat in df_cible["contrat"].unique():
                ligne = {"contrat": contrat}
                conso_2025 = df_cible[df_cible["contrat"] == contrat]["consommation"].values[0]
                ligne["mois_analyse"] = f"{mois_analyse:02d}"
                ligne["annee_analyse"] = annee_analyse
                ligne["consommation_2025"] = conso_2025

                valeurs_prec = []
                for i in range(1, nb_annees + 1):
                    annee_ref = annee_analyse - i
                    conso_prec = df[(df["contrat"] == contrat) & (df["mois"] == mois_analyse) & (df["annee"] == annee_ref)]["consommation"]
                    val = conso_prec.values[0] if not conso_prec.empty else 0
                    ligne[f"conso_{annee_ref}"] = val
                    valeurs_prec.append(val)

                moyenne_prec, variation, statut = get_statut(conso_2025, valeurs_prec)
                ligne.update({
                    "moyenne_N_annees": moyenne_prec,
                    "variation_%": variation,
                    "statut": statut
                })
                final_data.append(ligne)
        else:
            df_cible = df[df["annee"] == annee_analyse].groupby("contrat")["consommation"].sum().reset_index()
            for contrat in df_cible["contrat"].unique():
                ligne = {"contrat": contrat}
                conso_2025 = df_cible[df_cible["contrat"] == contrat]["consommation"].values[0]
                ligne["annee_analyse"] = annee_analyse
                ligne["consommation_2025"] = conso_2025

                valeurs_prec = []
                for i in range(1, nb_annees + 1):
                    annee_ref = annee_analyse - i
                    conso_prec = df[(df["contrat"] == contrat) & (df["annee"] == annee_ref)].groupby("contrat")["consommation"].sum()
                    val = conso_prec.values[0] if not conso_prec.empty else 0
                    ligne[f"conso_{annee_ref}"] = val
                    valeurs_prec.append(val)

                moyenne_prec, variation, statut = get_statut(conso_2025, valeurs_prec)
                ligne.update({
                    "moyenne_N_annees": moyenne_prec,
                    "variation_%": variation,
                    "statut": statut
                })
                final_data.append(ligne)

        df_final = pd.DataFrame(final_data)
        output = BytesIO()
        df_final.to_excel(output, index=False, engine="openpyxl")
        output.seek(0)
        contrat_label = contrat_num or "tous"
        filename = f"analyse_resultat_{contrat_label}_{annee_analyse}.xlsx"

        return send_file(
            output,
            as_attachment=True,
            download_name=filename,
            mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

    except Exception as e:
        print("=== ERREUR analyse ===")
        print(e)
        return jsonify({"error": str(e)}), 500
#-----------------------debug-------------------------------
@app.route('/debug/contrats')
def debug_contrats():
    contrats = Contrat.query.all()
    data = []
    for c in contrats:
        data.append({
            "id": c.id,
            "numero_contrat": c.numero_contrat,
            "date_resiliation": str(c.date_resiliation) if c.date_resiliation else None
        })
    return jsonify(data)


# ===================== INITIALISATION =====================
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)