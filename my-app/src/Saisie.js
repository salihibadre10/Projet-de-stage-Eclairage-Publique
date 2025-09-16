import React, { useState, useEffect } from 'react';

function Saisie() {
  const [contrats, setContrats] = useState([]);
  const [mode, setMode] = useState('ajouter'); // 👈 mode = 'ajouter' ou 'resiliation'
  const [form, setForm] = useState({
    numero_contrat: '',
    Annee_mise_en_service: '',
    adresse: '',
    latitude: '',
    longitude: '',
    numero_compteur: '',
    calibre: '',
    code_logique: '',
    puissance_installee: '',
  });

  const [fichier, setFichier] = useState(null);
  const [message, setMessage] = useState('');

  useEffect(() => {
    fetch('http://localhost:5000/contrats')
      .then(res => res.json())
      .then(data => setContrats(data));
  }, []);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setForm(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    const data = new FormData();
    Object.entries(form).forEach(([key, value]) => {
      data.append(key, value);
    });
    fetch('http://localhost:5000/saisie', {
      method: 'POST',
      body: data
    })
      .then(res => res.text())
      .then(msg => {
        alert(msg);
        setForm({
          numero_contrat: '',
          Annee_mise_en_service: '',
          adresse: '',
          latitude: '',
          longitude: '',
          numero_compteur: '',
          calibre: '',
          code_logique: '',
          puissance_installee: '',
        });
        // Recharger les contrats
        return fetch('http://localhost:5000/contrats')
          .then(res => res.json())
          .then(data => setContrats(data));
      })
      .catch(err => alert('Erreur: ' + err));
  };

  const handleUpload = async () => {
    if (!fichier) {
      setMessage("⚠️ Choisissez un fichier avant d'importer.");
      return;
    }
    const formData = new FormData();
    formData.append("fichier_excel", fichier);

    try {
      const response = await fetch("http://localhost:5000/resiliation", {
        method: "POST",
        body: formData,
      });

      const result = await response.json();
      if (response.ok) {
        setMessage(result.message);
      } else {
        setMessage("Erreur : " + (result.error || "import échoué"));
      }
    } catch (err) {
      console.error("Erreur import:", err);
      setMessage("❌ Erreur de connexion au serveur.");
    }
  };

  return (
    <div style={{ maxWidth: 700, margin: 'auto', padding: 20 }}>
      <h2>Ajouter / Résilier un contrat</h2>
      <div style={{ marginBottom: 20 }}>
        <button onClick={() => setMode('ajouter')} style={{ marginRight: 10 }}>
          ➕ Ajouter un contrat
        </button>
        <button onClick={() => setMode('resiliation')}>
          ✅ Résilier un contrat
        </button>
      </div>

      {mode === 'ajouter' && (
        <form onSubmit={handleSubmit}>
          <input type="number" name="numero_contrat" placeholder="N° contrat" value={form.numero_contrat} onChange={handleChange} required /><br /><br />
          <input type="number" name="Annee_mise_en_service" placeholder="Année mise en service" value={form.Annee_mise_en_service} onChange={handleChange} required /><br /><br />
          <input type="text" name="adresse" placeholder="Adresse" value={form.adresse} onChange={handleChange} /><br /><br />
          <input type="number" name="latitude" placeholder="Latitude" value={form.latitude} onChange={handleChange} /><br /><br />
          <input type="number" name="longitude" placeholder="Longitude" value={form.longitude} onChange={handleChange} /><br /><br />
          <input type="text" name="numero_compteur" placeholder="N° compteur" value={form.numero_compteur} onChange={handleChange} required /><br /><br />
          <input type="number" name="calibre" placeholder="Calibre" value={form.calibre} onChange={handleChange} /><br /><br />
          <input type="text" name="code_logique" placeholder="Code logique" value={form.code_logique} onChange={handleChange} required /><br /><br />
          <input type="text" name="puissance_installee" placeholder="Puissance installée" value={form.puissance_installee} onChange={handleChange} /><br /><br />
          <button type="submit">✅ Ajouter</button>
        </form>
      )}

      {mode === 'resiliation' && (
        <div>
          <h3>Importer un fichier Excel de résiliation</h3>
          <input
            type="file"
            accept=".xlsx"
            onChange={(e) => setFichier(e.target.files[0])}
          /><br /><br />
          <button onClick={handleUpload}>📂 Importer</button>
          <p>{message}</p>
        </div>
      )}
    </div>
  );
}

export default Saisie;
