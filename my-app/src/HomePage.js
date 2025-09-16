import React from 'react';
import { useNavigate } from 'react-router-dom';

function HomePage() {
  const navigate = useNavigate();

  return (
    <div style={{ textAlign: 'center', padding: 50 }}>
      <h1>Bienvenue</h1>
      <button onClick={() => navigate('/saisie')}>➕ Ajouter/Supprimer un Contrat</button><br /><br />
      <button onClick={() => navigate('/facture')}>⬆️ Importer un État de Facturation</button><br /><br />
      <button onClick={() => navigate('/visualisation')}>📄 Table des Contrats</button><br /><br />
      <button onClick={() => navigate('/analyse')}>📊 Analyse</button>
    </div>
  );
}

export default HomePage;   