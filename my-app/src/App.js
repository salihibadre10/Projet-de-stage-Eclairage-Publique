import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import HomePage from './HomePage';
import Saisie from './Saisie';        // ton formulaire actuel
import Facture from './Facture';        // à créer pour les Factures
import Analyse from './Analyse';      // à créer pour l’analyse
import Visualisation from './Visualisation';

function App() {
  return (
    <Router>
      <Routes>
        <Route path="/" element={<HomePage />} />
        <Route path="/saisie" element={<Saisie />} />
        <Route path="/facture" element={<Facture />} />
        <Route path="/visualisation" element={<Visualisation />} />
        <Route path="/analyse" element={<Analyse />} />
      </Routes>
    </Router>
  );
}

export default App; 