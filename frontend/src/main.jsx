import React from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import App from './pages/App'
import Login from './pages/Login'
import './styles.css'
function Guard({ children }) { return localStorage.getItem('ajaia_token') ? children : <Navigate to="/login" replace /> }
createRoot(document.getElementById('root')).render(<React.StrictMode><BrowserRouter><Routes><Route path="/login" element={<Login/>}/><Route path="/*" element={<Guard><App/></Guard>}/></Routes></BrowserRouter></React.StrictMode>)
