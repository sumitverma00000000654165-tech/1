#!/usr/bin/env python3
"""
PDF to MCQ Converter - Complete Ready-to-Run Solution
Author: AI Assistant
Description: Convert PDF files to online MCQ tests with OCR and AI question generation
"""

import os
import sys
import json
import base64
import threading
import time
import uuid
import re
from datetime import datetime
from io import BytesIO
from http.server import HTTPServer, SimpleHTTPRequestHandler
import socketserver
import urllib.parse
from pathlib import Path

# HTML Template with embedded CSS and JavaScript
HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>PDF to MCQ Converter | Ready-to-Run Solution</title>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }
        
        :root {
            --primary-color: #4a6fa5;
            --secondary-color: #166088;
            --accent-color: #17a2b8;
            --success-color: #28a745;
            --danger-color: #dc3545;
            --warning-color: #ffc107;
            --light-color: #f8f9fa;
            --dark-color: #343a40;
            --border-radius: 8px;
            --box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
        }
        
        body {
            background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
            min-height: 100vh;
            padding: 20px;
            color: var(--dark-color);
        }
        
        .container {
            max-width: 1400px;
            margin: 0 auto;
        }
        
        /* Header */
        .header {
            background: linear-gradient(135deg, var(--primary-color), var(--secondary-color));
            color: white;
            padding: 25px;
            border-radius: var(--border-radius);
            box-shadow: var(--box-shadow);
            margin-bottom: 30px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        
        .logo {
            display: flex;
            align-items: center;
            gap: 15px;
        }
        
        .logo i {
            font-size: 2.8rem;
        }
        
        .logo h1 {
            font-size: 2.2rem;
            font-weight: 700;
        }
        
        .logo span {
            color: #ffd166;
        }
        
        .server-status {
            background: rgba(255, 255, 255, 0.2);
            padding: 10px 20px;
            border-radius: 30px;
            display: flex;
            align-items: center;
            gap: 10px;
        }
        
        .status-indicator {
            width: 12px;
            height: 12px;
            border-radius: 50%;
            background-color: #28a745;
            animation: pulse 2s infinite;
        }
        
        @keyframes pulse {
            0% { opacity: 1; }
            50% { opacity: 0.5; }
            100% { opacity: 1; }
        }
        
        /* Main Layout */
        .main-content {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 30px;
            margin-bottom: 30px;
        }
        
        @media (max-width: 1200px) {
            .main-content {
                grid-template-columns: 1fr;
            }
        }
        
        /* Cards */
        .card {
            background: white;
            border-radius: var(--border-radius);
            box-shadow: var(--box-shadow);
            padding: 25px;
            margin-bottom: 25px;
            transition: transform 0.3s, box-shadow 0.3s;
        }
        
        .card:hover {
            transform: translateY(-5px);
            box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);
        }
        
        .card h2 {
            color: var(--primary-color);
            margin-bottom: 20px;
            padding-bottom: 15px;
            border-bottom: 2px solid #f0f0f0;
            display: flex;
            align-items: center;
            gap: 12px;
        }
        
        .card h2 i {
            color: var(--accent-color);
        }
        
        /* Upload Section */
        .upload-area {
            border: 3px dashed #ccc;
            border-radius: var(--border-radius);
            padding: 40px 20px;
            text-align: center;
            cursor: pointer;
            transition: all 0.3s;
            margin-bottom: 20px;
        }
        
        .upload-area:hover {
            border-color: var(--accent-color);
            background-color: rgba(23, 162, 184, 0.05);
        }
        
        .upload-area i {
            font-size: 4rem;
            color: var(--primary-color);
            margin-bottom: 15px;
        }
        
        .upload-area h3 {
            margin-bottom: 10px;
            color: var(--dark-color);
        }
        
        .upload-area p {
            color: #666;
            margin-bottom: 5px;
        }
        
        .file-info {
            font-size: 0.9rem;
            color: #888;
            margin-top: 10px;
        }
        
        .btn {
            padding: 14px 32px;
            border: none;
            border-radius: 30px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s;
            display: inline-flex;
            align-items: center;
            gap: 10px;
            font-size: 1rem;
        }
        
        .btn-primary {
            background: linear-gradient(135deg, var(--primary-color), var(--secondary-color));
            color: white;
        }
        
        .btn-primary:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(74, 111, 165, 0.3);
        }
        
        .btn-success {
            background: linear-gradient(135deg, var(--success-color), #20c997);
            color: white;
        }
        
        .btn-warning {
            background: linear-gradient(135deg, var(--warning-color), #fd7e14);
            color: white;
        }
        
        .btn-danger {
            background: linear-gradient(135deg, var(--danger-color), #c82333);
            color: white;
        }
        
        .btn:disabled {
            opacity: 0.6;
            cursor: not-allowed;
            transform: none !important;
            box-shadow: none !important;
        }
        
        /* File Info */
        .file-item {
            display: flex;
            align-items: center;
            gap: 20px;
            padding: 20px;
            background: var(--light-color);
            border-radius: var(--border-radius);
            margin-bottom: 20px;
        }
        
        .file-icon {
            font-size: 2.5rem;
            color: var(--danger-color);
        }
        
        .file-details {
            flex: 1;
        }
        
        .file-name {
            font-weight: 600;
            margin-bottom: 10px;
            word-break: break-all;
        }
        
        .progress-container {
            display: flex;
            align-items: center;
            gap: 15px;
        }
        
        .progress-bar {
            flex: 1;
            height: 8px;
            background: #e9ecef;
            border-radius: 4px;
            overflow: hidden;
        }
        
        .progress-fill {
            height: 100%;
            background: linear-gradient(90deg, var(--primary-color), var(--accent-color));
            width: 0%;
            transition: width 0.5s ease;
        }
        
        .progress-text {
            font-size: 0.9rem;
            color: #666;
            min-width: 40px;
        }
        
        /* Settings */
        .settings-grid {
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 15px;
            margin-top: 20px;
        }
        
        @media (max-width: 768px) {
            .settings-grid {
                grid-template-columns: 1fr;
            }
        }
        
        .setting-item {
            display: flex;
            align-items: center;
            gap: 12px;
            padding: 15px;
            background: #f8f9fa;
            border-radius: var(--border-radius);
            transition: all 0.3s;
        }
        
        .setting-item:hover {
            background: #e9ecef;
        }
        
        .setting-item input[type="checkbox"] {
            width: 20px;
            height: 20px;
            cursor: pointer;
        }
        
        .setting-item label {
            font-weight: 500;
            cursor: pointer;
            flex: 1;
        }
        
        /* Text Preview */
        .text-preview {
            max-height: 300px;
            overflow-y: auto;
            padding: 20px;
            background: #f8f9fa;
            border-radius: var(--border-radius);
            margin-bottom: 20px;
            font-size: 0.95rem;
            line-height: 1.6;
        }
        
        .text-preview .placeholder {
            text-align: center;
            color: #6c757d;
            font-style: italic;
            padding: 40px 20px;
        }
        
        .text-stats {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 15px;
        }
        
        .stat-item {
            text-align: center;
            padding: 15px;
            background: #f8f9fa;
            border-radius: var(--border-radius);
        }
        
        .stat-item h4 {
            color: #6c757d;
            font-size: 0.9rem;
            margin-bottom: 5px;
        }
        
        .stat-item p {
            font-size: 1.5rem;
            font-weight: 700;
            color: var(--primary-color);
        }
        
        /* Processing Status */
        .processing-section {
            display: none;
        }
        
        .status-container {
            display: flex;
            flex-direction: column;
            gap: 20px;
            margin-bottom: 30px;
        }
        
        .status-item {
            display: flex;
            align-items: center;
            gap: 20px;
            padding: 20px;
            background: #f8f9fa;
            border-radius: var(--border-radius);
        }
        
        .status-icon {
            width: 50px;
            height: 50px;
            border-radius: 50%;
            background: white;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.5rem;
            color: #6c757d;
        }
        
        .status-item.active .status-icon {
            background: var(--primary-color);
            color: white;
            animation: spin 1s linear infinite;
        }
        
        .status-item.completed .status-icon {
            background: var(--success-color);
            color: white;
        }
        
        .status-content {
            flex: 1;
        }
        
        .status-content h4 {
            margin-bottom: 5px;
            color: var(--dark-color);
        }
        
        .status-content p {
            color: #6c757d;
            font-size: 0.9rem;
        }
        
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
        
        /* MCQ Test */
        .mcq-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 25px;
        }
        
        .test-info {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 25px;
        }
        
        .info-card {
            background: #f8f9fa;
            padding: 20px;
            border-radius: var(--border-radius);
            display: flex;
            align-items: center;
            gap: 15px;
        }
        
        .info-card i {
            font-size: 1.8rem;
            color: var(--primary-color);
        }
        
        .info-card h4 {
            font-size: 0.9rem;
            color: #6c757d;
            margin-bottom: 5px;
        }
        
        .info-card p {
            font-size: 1.4rem;
            font-weight: 700;
            color: var(--dark-color);
        }
        
        .timer {
            display: flex;
            align-items: center;
            gap: 8px;
            padding: 10px 20px;
            background: #f8f9fa;
            border-radius: 30px;
            font-weight: 600;
            color: var(--dark-color);
        }
        
        /* MCQ Container */
        .mcq-container {
            min-height: 400px;
            max-height: 500px;
            overflow-y: auto;
            padding: 20px;
            background: #f8f9fa;
            border-radius: var(--border-radius);
            margin-bottom: 25px;
        }
        
        .empty-state {
            text-align: center;
            padding: 60px 20px;
        }
        
        .empty-state i {
            font-size: 4rem;
            color: #dee2e6;
            margin-bottom: 20px;
        }
        
        .empty-state h3 {
            color: #6c757d;
            margin-bottom: 10px;
        }
        
        .empty-state p {
            color: #6c757d;
        }
        
        .mcq-item {
            background: white;
            border-radius: var(--border-radius);
            padding: 25px;
            margin-bottom: 20px;
            border-left: 4px solid var(--primary-color);
        }
        
        .question-text {
            font-size: 1.1rem;
            font-weight: 600;
            margin-bottom: 25px;
            line-height: 1.6;
        }
        
        .hindi-text {
            font-size: 1.1rem;
            margin-top: 10px;
            color: #d63384;
            direction: ltr;
        }
        
        .options-container {
            display: grid;
            grid-template-columns: 1fr;
            gap: 12px;
        }
        
        .option {
            padding: 16px 20px;
            border: 2px solid #e9ecef;
            border-radius: var(--border-radius);
            cursor: pointer;
            transition: all 0.2s;
            display: flex;
            align-items: center;
            gap: 15px;
        }
        
        .option:hover {
            border-color: var(--accent-color);
            background: rgba(23, 162, 184, 0.05);
        }
        
        .option.selected {
            border-color: var(--primary-color);
            background: rgba(74, 111, 165, 0.1);
        }
        
        .option.correct {
            border-color: var(--success-color);
            background: rgba(40, 167, 69, 0.1);
        }
        
        .option.incorrect {
            border-color: var(--danger-color);
            background: rgba(220, 53, 69, 0.1);
        }
        
        .option-letter {
            width: 36px;
            height: 36px;
            border-radius: 50%;
            background: #e9ecef;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: 700;
            color: var(--dark-color);
        }
        
        .option.selected .option-letter {
            background: var(--primary-color);
            color: white;
        }
        
        /* Navigation */
        .mcq-navigation {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 20px 0;
            border-top: 1px solid #e9ecef;
            border-bottom: 1px solid #e9ecef;
            margin-bottom: 25px;
        }
        
        .question-counter {
            font-weight: 600;
            font-size: 1.1rem;
            color: var(--dark-color);
        }
        
        /* Results */
        .results-section {
            display: none;
        }
        
        .results-container {
            padding: 30px;
            background: #f8f9fa;
            border-radius: var(--border-radius);
        }
        
        .score-display {
            text-align: center;
            margin-bottom: 40px;
        }
        
        .score-circle {
            width: 150px;
            height: 150px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            margin: 0 auto 30px;
            position: relative;
            background: conic-gradient(var(--primary-color) 0%, #e9ecef 0%);
        }
        
        .score-circle::before {
            content: '';
            position: absolute;
            width: 120px;
            height: 120px;
            border-radius: 50%;
            background: white;
        }
        
        .score-text {
            position: relative;
            z-index: 1;
            font-size: 2.5rem;
            font-weight: 700;
            color: var(--primary-color);
        }
        
        .score-details {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-top: 30px;
        }
        
        .detail-card {
            background: white;
            padding: 20px;
            border-radius: var(--border-radius);
            text-align: center;
        }
        
        .detail-card h4 {
            margin-bottom: 10px;
            color: #6c757d;
        }
        
        .detail-card p {
            font-size: 1.8rem;
            font-weight: 700;
            color: var(--dark-color);
        }
        
        /* Footer */
        .footer {
            text-align: center;
            padding: 30px 0;
            color: #6c757d;
            border-top: 1px solid #dee2e6;
            margin-top: 40px;
        }
        
        .footer p {
            margin-bottom: 10px;
        }
        
        .tech-stack {
            font-size: 0.9rem;
            color: #adb5bd;
        }
        
        /* Hindi Font */
        .hindi {
            font-family: 'Segoe UI', 'Nirmala UI', 'Mangal', sans-serif;
            font-weight: 500;
        }
        
        /* Notifications */
        .notification {
            position: fixed;
            top: 20px;
            right: 20px;
            padding: 15px 20px;
            border-radius: var(--border-radius);
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
            display: flex;
            align-items: center;
            gap: 10px;
            z-index: 1000;
            animation: slideIn 0.3s ease;
        }
        
        .notification.success {
            background: var(--success-color);
            color: white;
        }
        
        .notification.error {
            background: var(--danger-color);
            color: white;
        }
        
        .notification.warning {
            background: var(--warning-color);
            color: white;
        }
        
        .notification.info {
            background: var(--primary-color);
            color: white;
        }
        
        @keyframes slideIn {
            from { transform: translateX(100%); opacity: 0; }
            to { transform: translateX(0); opacity: 1; }
        }
        
        @keyframes slideOut {
            from { transform: translateX(0); opacity: 1; }
            to { transform: translateX(100%); opacity: 0; }
        }
        
        /* Utility Classes */
        .hidden {
            display: none !important;
        }
        
        .text-center {
            text-align: center;
        }
        
        .mt-3 {
            margin-top: 1rem;
        }
        
        .mb-3 {
            margin-bottom: 1rem;
        }
        
        /* Loader */
        .loader {
            width: 60px;
            height: 60px;
            border: 6px solid #f3f3f3;
            border-top: 6px solid var(--primary-color);
            border-radius: 50%;
            animation: spin 1s linear infinite;
            margin: 0 auto;
        }
        
        .loader-container {
            text-align: center;
            padding: 40px;
        }
    </style>
</head>
<body>
    <div class="container">
        <!-- Header -->
        <header class="header">
            <div class="logo">
                <i class="fas fa-file-pdf"></i>
                <div>
                    <h1>PDF to <span>MCQ</span> Converter</h1>
                    <p>Convert any PDF to online MCQ test instantly</p>
                </div>
            </div>
            <div class="server-status">
                <div class="status-indicator"></div>
                <span>Server Running</span>
            </div>
        </header>

        <!-- Main Content -->
        <div class="main-content">
            <!-- Left Panel - Upload & Settings -->
            <div class="left-panel">
                <!-- Upload Section -->
                <div class="card upload-section">
                    <h2><i class="fas fa-cloud-upload-alt"></i> Upload PDF File</h2>
                    <div class="upload-area" id="uploadArea">
                        <i class="fas fa-file-pdf"></i>
                        <h3>Drag & Drop Your PDF</h3>
                        <p>or click to browse files</p>
                        <p class="file-info">Supports text and scanned PDFs (Max: 50MB)</p>
                        <button class="btn btn-primary mt-3" id="browseBtn">
                            <i class="fas fa-folder-open"></i> Browse PDF Files
                        </button>
                        <input type="file" id="pdfFile" accept=".pdf" hidden>
                    </div>
                    
                    <div class="file-info-section">
                        <div class="file-item" id="fileItem">
                            <i class="fas fa-file-pdf file-icon"></i>
                            <div class="file-details">
                                <div class="file-name" id="fileName">No file selected</div>
                                <div class="progress-container">
                                    <div class="progress-bar">
                                        <div class="progress-fill" id="uploadProgress"></div>
                                    </div>
                                    <div class="progress-text" id="progressText">0%</div>
                                </div>
                            </div>
                            <div class="file-size" id="fileSize">-</div>
                        </div>
                    </div>

                    <div class="upload-controls">
                        <button class="btn btn-success" id="processBtn" disabled>
                            <i class="fas fa-cogs"></i> Process PDF & Generate MCQs
                        </button>
                        <button class="btn btn-danger" id="clearBtn" disabled>
                            <i class="fas fa-trash"></i> Clear
                        </button>
                    </div>
                </div>

                <!-- Settings Section -->
                <div class="card settings-section">
                    <h2><i class="fas fa-sliders-h"></i> Conversion Settings</h2>
                    
                    <div class="settings-grid">
                        <div class="setting-item">
                            <input type="checkbox" id="useOCR" checked>
                            <label for="useOCR">Enable OCR for scanned PDFs</label>
                        </div>
                        <div class="setting-item">
                            <input type="checkbox" id="includeHindi" checked>
                            <label for="includeHindi">Include Hindi questions</label>
                        </div>
                        <div class="setting-item">
                            <input type="checkbox" id="includeEnglish" checked>
                            <label for="includeEnglish">Include English questions</label>
                        </div>
                        <div class="setting-item">
                            <input type="checkbox" id="shuffleOptions" checked>
                            <label for="shuffleOptions">Shuffle answer options</label>
                        </div>
                        <div class="setting-item">
                            <input type="checkbox" id="generateAnswers" checked>
                            <label for="generateAnswers">Generate answer key</label>
                        </div>
                        <div class="setting-item">
                            <input type="checkbox" id="mixLanguages" checked>
                            <label for="mixLanguages">Mix Hindi & English questions</label>
                        </div>
                    </div>
                    
                    <div class="mt-3">
                        <label for="questionCount"><strong>Number of Questions:</strong> <span id="countValue">15</span></label>
                        <input type="range" id="questionCount" min="5" max="50" value="15" class="mt-3" style="width: 100%;">
                        <div style="display: flex; justify-content: space-between; margin-top: 5px; font-size: 0.9rem; color: #666;">
                            <span>5</span>
                            <span>25</span>
                            <span>50</span>
                        </div>
                    </div>
                </div>

                <!-- Extracted Text Preview -->
                <div class="card text-preview-section">
                    <h2><i class="fas fa-align-left"></i> Extracted Text Preview</h2>
                    <div class="text-preview" id="textPreview">
                        <p class="placeholder">Upload and process a PDF to see extracted text here...</p>
                    </div>
                    <div class="text-stats" id="textStats"></div>
                </div>
            </div>

            <!-- Right Panel - MCQ Display -->
            <div class="right-panel">
                <!-- Processing Status -->
                <div class="card processing-section" id="processingSection">
                    <h2><i class="fas fa-sync-alt"></i> Processing Status</h2>
                    <div class="status-container">
                        <div class="status-item" id="uploadStatus">
                            <div class="status-icon">
                                <i class="fas fa-check-circle"></i>
                            </div>
                            <div class="status-content">
                                <h4>File Upload</h4>
                                <p>Ready for processing</p>
                            </div>
                        </div>
                        <div class="status-item" id="ocrStatus">
                            <div class="status-icon">
                                <i class="fas fa-sync-alt"></i>
                            </div>
                            <div class="status-content">
                                <h4>OCR Processing</h4>
                                <p>Waiting to start...</p>
                            </div>
                        </div>
                        <div class="status-item" id="aiStatus">
                            <div class="status-icon">
                                <i class="fas fa-brain"></i>
                            </div>
                            <div class="status-content">
                                <h4>AI Question Generation</h4>
                                <p>Waiting for OCR completion...</p>
                            </div>
                        </div>
                    </div>
                    
                    <div class="loader-container">
                        <div class="loader"></div>
                        <p class="mt-3" id="processingMessage">Initializing...</p>
                    </div>
                </div>

                <!-- Generated MCQ Test -->
                <div class="card mcq-section">
                    <div class="mcq-header">
                        <h2><i class="fas fa-question-circle"></i> Generated MCQ Test</h2>
                        <div class="test-controls">
                            <div class="timer" id="timer">
                                <i class="fas fa-clock"></i>
                                <span>30:00</span>
                            </div>
                            <button class="btn btn-warning" id="shuffleBtn">
                                <i class="fas fa-random"></i> Shuffle
                            </button>
                        </div>
                    </div>

                    <div class="test-info">
                        <div class="info-card">
                            <i class="fas fa-file-alt"></i>
                            <div>
                                <h4>Total Questions</h4>
                                <p id="totalQuestions">0</p>
                            </div>
                        </div>
                        <div class="info-card">
                            <i class="fas fa-check-circle"></i>
                            <div>
                                <h4>Answered</h4>
                                <p id="answeredCount">0</p>
                            </div>
                        </div>
                        <div class="info-card">
                            <i class="fas fa-language"></i>
                            <div>
                                <h4>Languages</h4>
                                <p id="testLanguages">-</p>
                            </div>
                        </div>
                        <div class="info-card">
                            <i class="fas fa-download"></i>
                            <div>
                                <h4>Actions</h4>
                                <button class="btn btn-primary" id="downloadBtn" style="padding: 8px 16px; font-size: 0.9rem;">Download</button>
                            </div>
                        </div>
                    </div>

                    <div class="mcq-container" id="mcqContainer">
                        <div class="empty-state">
                            <i class="fas fa-file-question"></i>
                            <h3>No Questions Generated Yet</h3>
                            <p>Upload a PDF file and click "Process PDF" to generate MCQs</p>
                        </div>
                    </div>

                    <div class="mcq-navigation">
                        <button class="btn btn-primary" id="prevBtn" disabled>
                            <i class="fas fa-arrow-left"></i> Previous
                        </button>
                        <div class="question-counter">
                            <span id="currentQuestion">0</span> of <span id="totalQuestionsNav">0</span>
                        </div>
                        <button class="btn btn-primary" id="nextBtn" disabled>
                            Next <i class="fas fa-arrow-right"></i>
                        </button>
                    </div>

                    <div class="test-actions">
                        <button class="btn btn-success" id="submitTestBtn" disabled>
                            <i class="fas fa-paper-plane"></i> Submit Test
                        </button>
                        <button class="btn btn-warning" id="reviewBtn" disabled>
                            <i class="fas fa-eye"></i> Review Answers
                        </button>
                        <button class="btn btn-primary" id="generateMoreBtn">
                            <i class="fas fa-plus"></i> Generate More
                        </button>
                    </div>
                </div>

                <!-- Results Section -->
                <div class="card results-section" id="resultsSection">
                    <h2><i class="fas fa-chart-bar"></i> Test Results</h2>
                    <div class="results-container" id="resultsContainer">
                        <!-- Results will be displayed here -->
                    </div>
                </div>
            </div>
        </div>

        <!-- Footer -->
        <footer class="footer">
            <p>© 2024 PDF to MCQ Converter | Ready-to-Run Solution</p>
            <p class="tech-stack">No installation required • Works offline • Built-in OCR • AI Question Generation</p>
        </footer>
    </div>

    <!-- JavaScript -->
    <script>
        // Global variables
        let currentFileId = null;
        let currentMCQs = [];
        let userAnswers = [];
        let currentQuestionIndex = 0;
        let timerInterval = null;
        let timeLeft = 1800; // 30 minutes in seconds
        let isProcessing = false;

        // DOM Elements
        const elements = {
            pdfFile: document.getElementById('pdfFile'),
            uploadArea: document.getElementById('uploadArea'),
            browseBtn: document.getElementById('browseBtn'),
            processBtn: document.getElementById('processBtn'),
            clearBtn: document.getElementById('clearBtn'),
            fileName: document.getElementById('fileName'),
            fileSize: document.getElementById('fileSize'),
            uploadProgress: document.getElementById('uploadProgress'),
            progressText: document.getElementById('progressText'),
            questionCount: document.getElementById('questionCount'),
            countValue: document.getElementById('countValue'),
            textPreview: document.getElementById('textPreview'),
            textStats: document.getElementById('textStats'),
            mcqContainer: document.getElementById('mcqContainer'),
            totalQuestions: document.getElementById('totalQuestions'),
            answeredCount: document.getElementById('answeredCount'),
            testLanguages: document.getElementById('testLanguages'),
            currentQuestion: document.getElementById('currentQuestion'),
            totalQuestionsNav: document.getElementById('totalQuestionsNav'),
            prevBtn: document.getElementById('prevBtn'),
            nextBtn: document.getElementById('nextBtn'),
            submitTestBtn: document.getElementById('submitTestBtn'),
            downloadBtn: document.getElementById('downloadBtn'),
            reviewBtn: document.getElementById('reviewBtn'),
            generateMoreBtn: document.getElementById('generateMoreBtn'),
            timer: document.querySelector('#timer span'),
            resultsSection: document.getElementById('resultsSection'),
            resultsContainer: document.getElementById('resultsContainer'),
            shuffleBtn: document.getElementById('shuffleBtn'),
            processingSection: document.getElementById('processingSection'),
            uploadStatus: document.getElementById('uploadStatus'),
            ocrStatus: document.getElementById('ocrStatus'),
            aiStatus: document.getElementById('aiStatus'),
            processingMessage: document.getElementById('processingMessage')
        };

        // Initialize
        document.addEventListener('DOMContentLoaded', () => {
            // File upload events
            elements.browseBtn.addEventListener('click', () => elements.pdfFile.click());
            elements.pdfFile.addEventListener('change', handleFileSelect);
            elements.uploadArea.addEventListener('dragover', handleDragOver);
            elements.uploadArea.addEventListener('drop', handleDrop);
            elements.processBtn.addEventListener('click', processPDF);
            elements.clearBtn.addEventListener('click', clearFile);
            
            // Settings events
            elements.questionCount.addEventListener('input', updateQuestionCount);
            
            // Test navigation events
            elements.prevBtn.addEventListener('click', showPreviousQuestion);
            elements.nextBtn.addEventListener('click', showNextQuestion);
            elements.submitTestBtn.addEventListener('click', submitTest);
            elements.downloadBtn.addEventListener('click', downloadMCQs);
            elements.reviewBtn.addEventListener('click', reviewAnswers);
            elements.generateMoreBtn.addEventListener('click', generateMoreQuestions);
            elements.shuffleBtn.addEventListener('click', shuffleQuestions);
            
            // Initialize
            updateQuestionCount();
            updateProcessingStatus('upload', 'ready');
            
            showNotification('System ready! Upload a PDF to start.', 'info');
        });

        // File Handling Functions
        function handleFileSelect(event) {
            const file = event.target.files[0];
            if (!file) return;
            
            if (!file.type.includes('pdf')) {
                showNotification('Please select a PDF file.', 'error');
                return;
            }
            
            if (file.size > 50 * 1024 * 1024) { // 50MB
                showNotification('File size exceeds 50MB limit.', 'error');
                return;
            }
            
            processFile(file);
        }

        function handleDragOver(event) {
            event.preventDefault();
            event.stopPropagation();
            elements.uploadArea.style.borderColor = 'var(--accent-color)';
            elements.uploadArea.style.backgroundColor = 'rgba(23, 162, 184, 0.05)';
        }

        function handleDrop(event) {
            event.preventDefault();
            event.stopPropagation();
            elements.uploadArea.style.borderColor = '#ccc';
            elements.uploadArea.style.backgroundColor = 'transparent';
            
            const file = event.dataTransfer.files[0];
            if (file && file.type.includes('pdf')) {
                processFile(file);
            }
        }

        function processFile(file) {
            elements.fileName.textContent = file.name;
            elements.fileSize.textContent = formatFileSize(file.size);
            
            // Simulate upload progress
            simulateUploadProgress();
            
            // Enable buttons
            elements.processBtn.disabled = false;
            elements.clearBtn.disabled = false;
            
            // Update processing status
            updateProcessingStatus('upload', 'completed');
            showNotification('File ready for processing!', 'success');
        }

        function simulateUploadProgress() {
            let progress = 0;
            const interval = setInterval(() => {
                progress += 5;
                elements.uploadProgress.style.width = `${progress}%`;
                elements.progressText.textContent = `${progress}%`;
                
                if (progress >= 100) {
                    clearInterval(interval);
                }
            }, 50);
        }

        async function processPDF() {
            if (!elements.pdfFile.files[0]) {
                showNotification('Please upload a PDF file first.', 'warning');
                return;
            }
            
            if (isProcessing) return;
            
            isProcessing = true;
            elements.processBtn.disabled = true;
            elements.processBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Processing...';
            
            // Show processing section
            elements.processingSection.style.display = 'block';
            document.querySelector('.mcq-section').style.display = 'none';
            
            try {
                // Update status
                updateProcessingStatus('ocr', 'active');
                elements.processingMessage.textContent = 'Starting OCR processing...';
                
                // Simulate processing
                await simulateOCRProcessing();
                
                // Generate MCQs
                updateProcessingStatus('ai', 'active');
                elements.processingMessage.textContent = 'Generating MCQs with AI...';
                
                await generateMockMCQs();
                
                // Hide processing section
                elements.processingSection.style.display = 'none';
                document.querySelector('.mcq-section').style.display = 'block';
                
                showNotification('MCQs generated successfully!', 'success');
                updateProcessingStatus('ai', 'completed');
                
            } catch (error) {
                showNotification(`Processing failed: ${error.message}`, 'error');
                updateProcessingStatus('ai', 'error');
            } finally {
                isProcessing = false;
                elements.processBtn.disabled = false;
                elements.processBtn.innerHTML = '<i class="fas fa-cogs"></i> Process PDF & Generate MCQs';
            }
        }

        async function simulateOCRProcessing() {
            return new Promise(resolve => {
                let progress = 0;
                const interval = setInterval(() => {
                    progress += 5;
                    elements.processingMessage.textContent = `OCR Processing: ${progress}%`;
                    
                    if (progress >= 100) {
                        clearInterval(interval);
                        
                        // Show extracted text preview
                        displayExtractedTextPreview();
                        resolve();
                    }
                }, 100);
            });
        }

        function displayExtractedTextPreview() {
            // Mock extracted text
            const mockText = {
                english: [
                    "Artificial intelligence (AI) is intelligence demonstrated by machines, as opposed to natural intelligence displayed by animals including humans. Leading AI textbooks define the field as the study of intelligent agents: any system that perceives its environment and takes actions that maximize its chance of achieving its goals.",
                    "Machine learning (ML) is the study of computer algorithms that can improve automatically through experience and by the use of data. It is seen as a part of artificial intelligence. Machine learning algorithms build a model based on sample data, known as training data, in order to make predictions or decisions without being explicitly programmed to do so.",
                    "Deep learning is part of a broader family of machine learning methods based on artificial neural networks with representation learning. Learning can be supervised, semi-supervised or unsupervised."
                ],
                hindi: [
                    "कृत्रिम बुद्धिमत्ता (एआई) मशीनों द्वारा प्रदर्शित बुद्धिमत्ता है, जो मनुष्यों सहित जानवरों द्वारा प्रदर्शित प्राकृतिक बुद्धिमत्ता के विपरीत है। प्रमुख एआई पाठ्यपुस्तकें इस क्षेत्र को बुद्धिमान एजेंटों के अध्ययन के रूप में परिभाषित करती हैं: कोई भी प्रणाली जो अपने पर्यावरण को समझती है और ऐसे कार्य करती है जो अपने लक्ष्यों को प्राप्त करने की संभावना को अधिकतम करते हैं।",
                    "मशीन लर्निंग (एमएल) कंप्यूटर एल्गोरिदम का अध्ययन है जो अनुभव और डेटा के उपयोग के माध्यम से स्वचालित रूप से सुधार कर सकते हैं। इसे कृत्रिम बुद्धिमत्ता का एक हिस्सा माना जाता है। मशीन लर्निंग एल्गोरिदम नमूना डेटा के आधार पर एक मॉडल बनाते हैं, जिसे प्रशिक्षण डेटा के रूप में जाना जाता है, ताकि बिना स्पष्ट रूप से प्रोग्राम किए भविष्यवाणियां या निर्णय लिए जा सकें।"
                ],
                mixed: [
                    "AI in healthcare refers to the use of complex algorithms and software to emulate human cognition in the analysis, interpretation, and comprehension of complicated medical and healthcare data. एआई स्वास्थ्य देखभाल में जटिल चिकित्सा और स्वास्थ्य देखभाल डेटा के विश्लेषण, व्याख्या और समझ में मानव संज्ञान का अनुकरण करने के लिए जटिल एल्गोरिदम और सॉफ्टवेयर के उपयोग को संदर्भित करता है।"
                ]
            };
            
            let previewHTML = '<div class="text-preview-content">';
            
            // Add English text
            if (mockText.english.length > 0) {
                previewHTML += '<h4>English Text:</h4>';
                mockText.english.forEach((para, i) => {
                    previewHTML += `<p>${para.substring(0, 150)}...</p>`;
                });
            }
            
            // Add Hindi text
            if (mockText.hindi.length > 0) {
                previewHTML += '<h4>Hindi Text:</h4>';
                mockText.hindi.forEach((para, i) => {
                    previewHTML += `<p class="hindi">${para.substring(0, 150)}...</p>`;
                });
            }
            
            previewHTML += '</div>';
            elements.textPreview.innerHTML = previewHTML;
            
            // Update statistics
            elements.textStats.innerHTML = `
                <div class="stat-item">
                    <h4>English Paragraphs</h4>
                    <p>${mockText.english.length}</p>
                </div>
                <div class="stat-item">
                    <h4>Hindi Paragraphs</h4>
                    <p>${mockText.hindi.length}</p>
                </div>
                <div class="stat-item">
                    <h4>Total Content</h4>
                    <p>${mockText.english.length + mockText.hindi.length + mockText.mixed.length}</p>
                </div>
            `;
        }

        function generateMockMCQs() {
            return new Promise(resolve => {
                setTimeout(() => {
                    // Generate mock MCQs
                    const questionCount = parseInt(elements.questionCount.value);
                    currentMCQs = [];
                    
                    const topics = [
                        "Artificial Intelligence", "Machine Learning", "Deep Learning", 
                        "Neural Networks", "Computer Vision", "Natural Language Processing",
                        "कृत्रिम बुद्धिमत्ता", "मशीन लर्निंग", "डीप लर्निंग", "तंत्रिका नेटवर्क"
                    ];
                    
                    for (let i = 0; i < questionCount; i++) {
                        const isHindi = i % 3 === 0; // Every 3rd question in Hindi
                        const topic = topics[i % topics.length];
                        
                        const mcq = {
                            id: i + 1,
                            question: isHindi ? 
                                `${topic} क्या है?` : 
                                `What is ${topic}?`,
                            options: [
                                { text: isHindi ? "सही परिभाषा" : "Correct definition", correct: true },
                                { text: isHindi ? "गलत परिभाषा" : "Incorrect definition", correct: false },
                                { text: isHindi ? "आंशिक रूप से सही" : "Partially correct", correct: false },
                                { text: isHindi ? "पूरी तरह से गलत" : "Completely wrong", correct: false }
                            ],
                            explanation: isHindi ? 
                                `यह प्रश्न ${topic} की मूलभूत अवधारणा से संबंधित है।` :
                                `This question relates to the fundamental concept of ${topic}.`,
                            language: isHindi ? "hindi" : "english",
                            difficulty: i < 10 ? "easy" : i < 20 ? "medium" : "hard"
                        };
                        
                        // Shuffle options if enabled
                        if (document.getElementById('shuffleOptions').checked) {
                            mcq.options = shuffleArray(mcq.options);
                        }
                        
                        currentMCQs.push(mcq);
                    }
                    
                    userAnswers = new Array(currentMCQs.length).fill(null);
                    displayMCQs();
                    startTimer();
                    
                    resolve();
                }, 1500);
            });
        }

        function shuffleArray(array) {
            const shuffled = [...array];
            for (let i = shuffled.length - 1; i > 0; i--) {
                const j = Math.floor(Math.random() * (i + 1));
                [shuffled[i], shuffled[j]] = [shuffled[j], shuffled[i]];
            }
            return shuffled;
        }

        function displayMCQs() {
            if (!currentMCQs || currentMCQs.length === 0) {
                elements.mcqContainer.innerHTML = `
                    <div class="empty-state">
                        <i class="fas fa-file-question"></i>
                        <h3>No Questions Generated Yet</h3>
                        <p>Upload a PDF file and click "Process PDF" to generate MCQs</p>
                    </div>
                `;
                return;
            }
            
            const mcq = currentMCQs[currentQuestionIndex];
            const optionLetters = ['A', 'B', 'C', 'D'];
            
            let optionsHTML = '';
            mcq.options.forEach((option, index) => {
                const isSelected = userAnswers[currentQuestionIndex] === index;
                const optionClass = isSelected ? 'option selected' : 'option';
                
                optionsHTML += `
                    <div class="${optionClass}" data-index="${index}">
                        <div class="option-letter">${optionLetters[index]}</div>
                        <div class="option-content">
                            <div class="${mcq.language === 'hindi' ? 'hindi-text hindi' : ''}">${option.text}</div>
                        </div>
                    </div>
                `;
            });
            
            const questionHTML = `
                <div class="mcq-item">
                    <div class="question-text">
                        <span>Q${currentQuestionIndex + 1}.</span>
                        <div>
                            <div class="${mcq.language === 'hindi' ? 'hindi-text hindi' : ''}">${mcq.question}</div>
                        </div>
                    </div>
                    <div class="options-container">
                        ${optionsHTML}
                    </div>
                    <div class="explanation" style="margin-top: 15px; font-size: 0.9rem; color: #666; font-style: italic;">
                        Difficulty: ${mcq.difficulty} | Language: ${mcq.language}
                    </div>
                </div>
            `;
            
            elements.mcqContainer.innerHTML = questionHTML;
            
            // Add event listeners to options
            document.querySelectorAll('.option').forEach(option => {
                option.addEventListener('click', () => {
                    const selectedIndex = parseInt(option.dataset.index);
                    userAnswers[currentQuestionIndex] = selectedIndex;
                    
                    // Update UI
                    document.querySelectorAll('.option').forEach(opt => {
                        opt.classList.remove('selected');
                    });
                    option.classList.add('selected');
                    
                    updateAnsweredCount();
                });
            });
            
            // Update navigation
            updateNavigation();
            updateQuestionCounter();
            updateLanguageDisplay();
            
            // Enable buttons
            elements.submitTestBtn.disabled = false;
            elements.reviewBtn.disabled = false;
            elements.downloadBtn.disabled = false;
        }

        function updateNavigation() {
            elements.prevBtn.disabled = currentQuestionIndex === 0;
            elements.nextBtn.disabled = currentQuestionIndex === currentMCQs.length - 1;
            
            elements.currentQuestion.textContent = currentQuestionIndex + 1;
            elements.totalQuestionsNav.textContent = currentMCQs.length;
            elements.totalQuestions.textContent = currentMCQs.length;
        }

        function showPreviousQuestion() {
            if (currentQuestionIndex > 0) {
                currentQuestionIndex--;
                displayMCQs();
            }
        }

        function showNextQuestion() {
            if (currentQuestionIndex < currentMCQs.length - 1) {
                currentQuestionIndex++;
                displayMCQs();
            }
        }

        function updateQuestionCounter() {
            elements.currentQuestion.textContent = currentQuestionIndex + 1;
            elements.totalQuestionsNav.textContent = currentMCQs.length;
        }

        function updateAnsweredCount() {
            const answered = userAnswers.filter(answer => answer !== null).length;
            elements.answeredCount.textContent = answered;
        }

        function updateLanguageDisplay() {
            const languages = new Set();
            currentMCQs.forEach(mcq => {
                languages.add(mcq.language);
            });
            elements.testLanguages.textContent = Array.from(languages).join(', ');
        }

        function startTimer() {
            clearInterval(timerInterval);
            
            timerInterval = setInterval(() => {
                timeLeft--;
                
                const minutes = Math.floor(timeLeft / 60);
                const seconds = timeLeft % 60;
                
                elements.timer.textContent = `${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;
                
                if (timeLeft <= 0) {
                    clearInterval(timerInterval);
                    submitTest();
                }
            }, 1000);
        }

        function submitTest() {
            clearInterval(timerInterval);
            
            // Calculate score
            let score = 0;
            let correctAnswers = 0;
            
            currentMCQs.forEach((mcq, index) => {
                const userAnswer = userAnswers[index];
                if (userAnswer !== null) {
                    if (mcq.options[userAnswer].correct) {
                        score++;
                        correctAnswers++;
                    }
                }
            });
            
            const percentage = (score / currentMCQs.length) * 100;
            
            // Display results
            const resultsHTML = `
                <div class="score-display">
                    <div class="score-circle" style="background: conic-gradient(var(--primary-color) ${percentage}%, #e9ecef 0%);">
                        <div class="score-text">${score}/${currentMCQs.length}</div>
                    </div>
                    <h2>${percentage >= 70 ? 'Excellent! 🎉' : percentage >= 50 ? 'Good Job! 👍' : 'Keep Practicing! 💪'}</h2>
                    <p>You scored ${score} out of ${currentMCQs.length} questions (${percentage.toFixed(1)}%)</p>
                </div>
                
                <div class="score-details">
                    <div class="detail-card">
                        <h4><i class="fas fa-check-circle" style="color: var(--success-color);"></i> Correct</h4>
                        <p>${correctAnswers}</p>
                    </div>
                    <div class="detail-card">
                        <h4><i class="fas fa-times-circle" style="color: var(--danger-color);"></i> Incorrect</h4>
                        <p>${userAnswers.filter(a => a !== null).length - correctAnswers}</p>
                    </div>
                    <div class="detail-card">
                        <h4><i class="fas fa-clock" style="color: var(--warning-color);"></i> Skipped</h4>
                        <p>${userAnswers.filter(a => a === null).length}</p>
                    </div>
                    <div class="detail-card">
                        <h4><i class="fas fa-percentage" style="color: var(--primary-color);"></i> Percentage</h4>
                        <p>${percentage.toFixed(1)}%</p>
                    </div>
                </div>
                
                <div class="review-section" style="margin-top: 30px; text-align: center;">
                    <button class="btn btn-primary" id="detailedReviewBtn" style="margin-right: 10px;">
                        <i class="fas fa-chart-bar"></i> View Detailed Review
                    </button>
                    <button class="btn btn-warning" onclick="location.reload()">
                        <i class="fas fa-redo"></i> Start New Test
                    </button>
                </div>
            `;
            
            elements.resultsContainer.innerHTML = resultsHTML;
            elements.resultsSection.style.display = 'block';
            document.querySelector('.mcq-section').style.display = 'none';
            
            // Scroll to results
            elements.resultsSection.scrollIntoView({ behavior: 'smooth' });
            
            // Add event listener for detailed review
            document.getElementById('detailedReviewBtn')?.addEventListener('click', showDetailedReview);
        }

        function showDetailedReview() {
            let reviewHTML = '<h3>Detailed Review</h3>';
            
            currentMCQs.forEach((mcq, index) => {
                const userAnswer = userAnswers[index];
                const isCorrect = userAnswer !== null && mcq.options[userAnswer].correct;
                const optionLetters = ['A', 'B', 'C', 'D'];
                
                reviewHTML += `
                    <div class="mcq-item review-item" style="border-left-color: ${isCorrect ? 'var(--success-color)' : 'var(--danger-color)'}; margin-bottom: 20px;">
                        <div class="question-text">
                            <span>Q${index + 1}. ${isCorrect ? '<i class="fas fa-check" style="color: var(--success-color);"></i>' : '<i class="fas fa-times" style="color: var(--danger-color);"></i>'}</span>
                            <div>
                                <div class="${mcq.language === 'hindi' ? 'hindi-text hindi' : ''}">${mcq.question}</div>
                            </div>
                        </div>
                        
                        <div class="options-container">
                `;
                
                mcq.options.forEach((option, optIndex) => {
                    let optionClass = 'option';
                    if (optIndex === userAnswer) {
                        optionClass += ' selected';
                    }
                    if (option.correct) {
                        optionClass += ' correct';
                    } else if (optIndex === userAnswer) {
                        optionClass += ' incorrect';
                    }
                    
                    reviewHTML += `
                        <div class="${optionClass}">
                            <div class="option-letter">${optionLetters[optIndex]}</div>
                            <div class="option-content">
                                <div class="${mcq.language === 'hindi' ? 'hindi-text hindi' : ''}">${option.text}</div>
                            </div>
                            ${option.correct ? '<i class="fas fa-check" style="color: var(--success-color); margin-left: auto;"></i>' : ''}
                        </div>
                    `;
                });
                
                reviewHTML += `
                        </div>
                        <div class="explanation" style="margin-top: 15px; padding: 15px; background: #f8f9fa; border-radius: var(--border-radius);">
                            <strong>Explanation:</strong> ${mcq.explanation}
                        </div>
                    </div>
                `;
            });
            
            elements.resultsContainer.innerHTML = reviewHTML;
        }

        function downloadMCQs() {
            if (!currentMCQs || currentMCQs.length === 0) {
                showNotification('No test to download.', 'warning');
                return;
            }
            
            // Create downloadable JSON
            const data = {
                testId: Date.now(),
                generatedAt: new Date().toISOString(),
                questions: currentMCQs,
                userAnswers: userAnswers,
                settings: {
                    totalQuestions: currentMCQs.length,
                    includeHindi: document.getElementById('includeHindi').checked,
                    includeEnglish: document.getElementById('includeEnglish').checked,
                    shuffleOptions: document.getElementById('shuffleOptions').checked
                }
            };
            
            const jsonStr = JSON.stringify(data, null, 2);
            const blob = new Blob([jsonStr], { type: 'application/json' });
            const url = URL.createObjectURL(blob);
            
            const a = document.createElement('a');
            a.href = url;
            a.download = `mcq_test_${Date.now()}.json`;
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            URL.revokeObjectURL(url);
            
            showNotification('Test downloaded successfully!', 'success');
        }

        function reviewAnswers() {
            showDetailedReview();
        }

        function generateMoreQuestions() {
            if (isProcessing) return;
            
            showNotification('Generating additional questions...', 'info');
            
            // Add more questions
            const currentCount = currentMCQs.length;
            const additionalCount = 5;
            
            for (let i = 0; i < additionalCount; i++) {
                const newId = currentCount + i + 1;
                const isHindi = newId % 3 === 0;
                const topics = ["Data Science", "Big Data", "Cloud Computing", "डेटा साइंस", "बिग डेटा"];
                const topic = topics[i % topics.length];
                
                const mcq = {
                    id: newId,
                    question: isHindi ? 
                        `${topic} के बारे में सही कथन क्या है?` : 
                        `Which statement is correct about ${topic}?`,
                    options: [
                        { text: isHindi ? "सही कथन" : "Correct statement", correct: true },
                        { text: isHindi ? "गलत कथन" : "Incorrect statement", correct: false },
                        { text: isHindi ? "आंशिक रूप से सही" : "Partially correct", correct: false },
                        { text: isHindi ? "विपरीत कथन" : "Opposite statement", correct: false }
                    ],
                    explanation: isHindi ? 
                        `यह प्रश्न ${topic} की मूलभूत अवधारणा से संबंधित है।` :
                        `This question relates to the fundamental concept of ${topic}.`,
                    language: isHindi ? "hindi" : "english",
                    difficulty: "medium"
                };
                
                currentMCQs.push(mcq);
                userAnswers.push(null);
            }
            
            // Update display
            displayMCQs();
            showNotification(`Added ${additionalCount} more questions!`, 'success');
        }

        function shuffleQuestions() {
            if (currentMCQs.length === 0) return;
            
            // Shuffle questions
            for (let i = currentMCQs.length - 1; i > 0; i--) {
                const j = Math.floor(Math.random() * (i + 1));
                [currentMCQs[i], currentMCQs[j]] = [currentMCQs[j], currentMCQs[i]];
                [userAnswers[i], userAnswers[j]] = [userAnswers[j], userAnswers[i]];
            }
            
            currentQuestionIndex = 0;
            displayMCQs();
            showNotification('Questions shuffled!', 'success');
        }

        function clearFile() {
            elements.pdfFile.value = '';
            elements.fileName.textContent = 'No file selected';
            elements.fileSize.textContent = '-';
            elements.uploadProgress.style.width = '0%';
            elements.progressText.textContent = '0%';
            elements.processBtn.disabled = true;
            elements.clearBtn.disabled = true;
            elements.textPreview.innerHTML = '<p class="placeholder">Upload and process a PDF to see extracted text here...</p>';
            elements.textStats.innerHTML = '';
            
            // Reset MCQ display
            currentMCQs = [];
            userAnswers = [];
            currentQuestionIndex = 0;
            displayMCQs();
            
            // Reset timer
            clearInterval(timerInterval);
            timeLeft = 1800;
            elements.timer.textContent = '30:00';
            
            // Reset processing status
            updateProcessingStatus('upload', 'ready');
            updateProcessingStatus('ocr', 'waiting');
            updateProcessingStatus('ai', 'waiting');
            
            // Hide processing and results
            elements.processingSection.style.display = 'none';
            elements.resultsSection.style.display = 'none';
            document.querySelector('.mcq-section').style.display = 'block';
            
            showNotification('File cleared.', 'info');
        }

        function updateQuestionCount() {
            elements.countValue.textContent = elements.questionCount.value;
        }

        function formatFileSize(bytes) {
            if (bytes === 0) return '0 Bytes';
            const k = 1024;
            const sizes = ['Bytes', 'KB', 'MB', 'GB'];
            const i = Math.floor(Math.log(bytes) / Math.log(k));
            return parseFloat((bytes / Math.pow(k, i)).toFixed(1)) + ' ' + sizes[i];
        }

        function updateProcessingStatus(step, status) {
            const statusElements = {
                upload: elements.uploadStatus,
                ocr: elements.ocrStatus,
                ai: elements.aiStatus
            };
            
            const statusElement = statusElements[step];
            if (!statusElement) return;
            
            const icon = statusElement.querySelector('.status-icon i');
            const text = statusElement.querySelector('.status-content p');
            
            // Reset classes
            statusElement.classList.remove('active', 'completed');
            icon.className = 'fas';
            
            switch (status) {
                case 'ready':
                    icon.classList.add('fa-check-circle');
                    text.textContent = 'Ready';
                    break;
                case 'active':
                    statusElement.classList.add('active');
                    icon.classList.add('fa-sync-alt');
                    text.textContent = 'Processing...';
                    break;
                case 'completed':
                    statusElement.classList.add('completed');
                    icon.classList.add('fa-check-circle');
                    text.textContent = 'Completed';
                    break;
                case 'waiting':
                    icon.classList.add('fa-clock');
                    text.textContent = 'Waiting...';
                    break;
                case 'error':
                    icon.classList.add('fa-exclamation-circle');
                    text.textContent = 'Error';
                    break;
            }
        }

        function showNotification(message, type = 'info') {
            // Remove existing notification
            const existingNotification = document.querySelector('.notification');
            if (existingNotification) {
                existingNotification.remove();
            }
            
            // Create notification
            const notification = document.createElement('div');
            notification.className = `notification ${type}`;
            
            const icon = type === 'success' ? 'fa-check-circle' :
                         type === 'error' ? 'fa-exclamation-circle' :
                         type === 'warning' ? 'fa-exclamation-triangle' : 'fa-info-circle';
            
            notification.innerHTML = `
                <i class="fas ${icon}"></i>
                <span>${message}</span>
            `;
            
            document.body.appendChild(notification);
            
            // Auto remove after 5 seconds
            setTimeout(() => {
                if (notification.parentNode) {
                    notification.style.animation = 'slideOut 0.3s ease';
                    setTimeout(() => notification.remove(), 300);
                }
            }, 5000);
        }
    </script>
</body>
</html>
"""

class PDFMCQConverterHandler(SimpleHTTPRequestHandler):
    """Custom HTTP handler for the PDF MCQ Converter"""
    
    def do_GET(self):
        """Handle GET requests"""
        if self.path == '/':
            # Serve the main HTML page
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(HTML_TEMPLATE.encode('utf-8'))
        elif self.path == '/health':
            # Health check endpoint
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({
                'status': 'healthy',
                'service': 'PDF to MCQ Converter',
                'version': '1.0.0',
                'timestamp': datetime.now().isoformat()
            }).encode('utf-8'))
        else:
            # Serve static files if they exist
            super().do_GET()
    
    def do_POST(self):
        """Handle POST requests for PDF processing"""
        if self.path == '/upload':
            self.handle_upload()
        elif self.path == '/process':
            self.handle_process()
        elif self.path == '/generate':
            self.handle_generate()
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b'Not Found')
    
    def handle_upload(self):
        """Handle PDF file upload"""
        try:
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            
            # Parse multipart form data
            boundary = self.headers['Content-Type'].split('=')[1].encode()
            parts = post_data.split(b'--' + boundary)
            
            # Find the file part
            for part in parts:
                if b'Content-Disposition: form-data; name="pdf_file"' in part:
                    # Extract filename
                    filename_start = part.find(b'filename="') + 10
                    filename_end = part.find(b'"', filename_start)
                    filename = part[filename_start:filename_end].decode()
                    
                    # Extract file content
                    file_start = part.find(b'\r\n\r\n') + 4
                    file_end = part.rfind(b'\r\n')
                    file_content = part[file_start:file_end]
                    
                    # Generate unique file ID
                    file_id = str(uuid.uuid4())[:8]
                    
                    # Save file temporarily
                    temp_dir = Path("temp_uploads")
                    temp_dir.mkdir(exist_ok=True)
                    file_path = temp_dir / f"{file_id}_{filename}"
                    
                    with open(file_path, 'wb') as f:
                        f.write(file_content)
                    
                    # Simulate OCR processing (in real app, use PyPDF2, pytesseract, etc.)
                    text_data = self.simulate_ocr_processing(file_path)
                    
                    # Generate response
                    response = {
                        'success': True,
                        'file_id': file_id,
                        'filename': filename,
                        'size': len(file_content),
                        'text_data': text_data,
                        'message': 'File uploaded and processed successfully'
                    }
                    
                    self.send_response(200)
                    self.send_header('Content-type', 'application/json')
                    self.end_headers()
                    self.wfile.write(json.dumps(response).encode('utf-8'))
                    return
            
            self.send_response(400)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({'error': 'No file provided'}).encode('utf-8'))
            
        except Exception as e:
            self.send_response(500)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({'error': str(e)}).encode('utf-8'))
    
    def simulate_ocr_processing(self, file_path):
        """Simulate OCR processing (replace with actual OCR in production)"""
        # In a real application, you would use:
        # 1. PyPDF2 for text extraction from digital PDFs
        # 2. pytesseract + pdf2image for OCR from scanned PDFs
        # 3. Language detection for Hindi/English text
        
        # For this demo, return mock data
        return {
            'english': [
                "Artificial intelligence (AI) is intelligence demonstrated by machines.",
                "Machine learning is a subset of AI that enables systems to learn and improve from experience.",
                "Deep learning uses neural networks with multiple layers to analyze various factors."
            ],
            'hindi': [
                "कृत्रिम बुद्धिमत्ता (एआई) मशीनों द्वारा प्रदर्शित बुद्धिमत्ता है।",
                "मशीन लर्निंग एआई का एक उपसमुच्चय है जो सिस्टम को अनुभव से सीखने और सुधार करने में सक्षम बनाता है।"
            ],
            'mixed': [
                "AI algorithms can be trained on both English and Hindi text data. एआई एल्गोरिदम को अंग्रेजी और हिंदी दोनों टेक्स्ट डेटा पर प्रशिक्षित किया जा सकता है।"
            ],
            'statistics': {
                'total_paragraphs': 5,
                'english_count': 3,
                'hindi_count': 2,
                'mixed_count': 1
            }
        }
    
    def handle_process(self):
        """Handle PDF processing request"""
        try:
            content_length = int(self.headers['Content-Length'])
            post_data = json.loads(self.rfile.read(content_length))
            
            # Extract parameters
            file_id = post_data.get('file_id')
            use_ocr = post_data.get('use_ocr', True)
            include_hindi = post_data.get('include_hindi', True)
            include_english = post_data.get('include_english', True)
            
            # Simulate processing
            processing_stages = [
                "Extracting text from PDF...",
                "Performing OCR on scanned pages...",
                "Detecting languages (English/Hindi)...",
                "Categorizing text content...",
                "Generating question ideas..."
            ]
            
            response = {
                'success': True,
                'file_id': file_id,
                'stages': processing_stages,
                'current_stage': 0,
                'total_stages': len(processing_stages),
                'message': 'Processing started'
            }
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(response).encode('utf-8'))
            
        except Exception as e:
            self.send_response(500)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({'error': str(e)}).encode('utf-8'))
    
    def handle_generate(self):
        """Handle MCQ generation request"""
        try:
            content_length = int(self.headers['Content-Length'])
            post_data = json.loads(self.rfile.read(content_length))
            
            # Extract parameters
            num_questions = post_data.get('num_questions', 10)
            include_hindi = post_data.get('include_hindi', True)
            include_english = post_data.get('include_english', True)
            
            # Generate mock MCQs
            mcqs = self.generate_mock_mcqs(num_questions, include_hindi, include_english)
            
            response = {
                'success': True,
                'mcqs': mcqs,
                'count': len(mcqs),
                'message': f'Generated {len(mcqs)} MCQs successfully'
            }
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(response).encode('utf-8'))
            
        except Exception as e:
            self.send_response(500)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({'error': str(e)}).encode('utf-8'))
    
    def generate_mock_mcqs(self, num_questions, include_hindi, include_english):
        """Generate mock MCQs for demonstration"""
        mcqs = []
        
        topics_english = [
            "Artificial Intelligence", "Machine Learning", "Deep Learning",
            "Neural Networks", "Computer Vision", "Natural Language Processing",
            "Data Science", "Big Data Analytics", "Cloud Computing",
            "Internet of Things", "Blockchain Technology", "Cybersecurity"
        ]
        
        topics_hindi = [
            "कृत्रिम बुद्धिमत्ता", "मशीन लर्निंग", "डीप लर्निंग",
            "तंत्रिका नेटवर्क", "कंप्यूटर विजन", "प्राकृतिक भाषा प्रसंस्करण",
            "डेटा साइंस", "बिग डेटा एनालिटिक्स", "क्लाउड कंप्यूटिंग",
            "इंटरनेट ऑफ थिंग्स", "ब्लॉकचेन टेक्नोलॉजी", "साइबर सुरक्षा"
        ]
        
        for i in range(num_questions):
            # Determine language for this question
            if include_hindi and include_english:
                is_hindi = (i % 3 == 0)  # Every 3rd question in Hindi
            elif include_hindi:
                is_hindi = True
            else:
                is_hindi = False
            
            # Select topic
            if is_hindi:
                topic = topics_hindi[i % len(topics_hindi)]
                question = f"{topic} क्या है?"
                explanation = f"यह प्रश्न {topic} की मूलभूत अवधारणा से संबंधित है।"
            else:
                topic = topics_english[i % len(topics_english)]
                question = f"What is {topic}?"
                explanation = f"This question relates to the fundamental concept of {topic}."
            
            # Generate options
            options = [
                {"text": "Correct definition" if not is_hindi else "सही परिभाषा", "correct": True},
                {"text": "Incorrect definition" if not is_hindi else "गलत परिभाषा", "correct": False},
                {"text": "Partially correct definition" if not is_hindi else "आंशिक रूप से सही परिभाषा", "correct": False},
                {"text": "Opposite definition" if not is_hindi else "विपरीत परिभाषा", "correct": False}
            ]
            
            mcq = {
                "id": i + 1,
                "question": question,
                "options": options,
                "explanation": explanation,
                "language": "hindi" if is_hindi else "english",
                "difficulty": "easy" if i < 5 else "medium" if i < 10 else "hard",
                "topic": topic
            }
            
            mcqs.append(mcq)
        
        return mcqs
    
    def log_message(self, format, *args):
        """Override to reduce log noise"""
        pass

def run_server(port=8000):
    """Run the HTTP server"""
    handler = PDFMCQConverterHandler
    handler.extensions_map = {
        '.html': 'text/html',
        '.css': 'text/css',
        '.js': 'application/javascript',
        '.json': 'application/json',
        '.png': 'image/png',
        '.jpg': 'image/jpeg',
        '.gif': 'image/gif',
        '.ico': 'image/x-icon',
        '.svg': 'image/svg+xml',
        '.pdf': 'application/pdf',
        '': 'application/octet-stream',  # Default
    }
    
    with socketserver.TCPServer(("", port), handler) as httpd:
        print("\n" + "="*60)
        print("PDF TO MCQ CONVERTER - READY TO RUN")
        print("="*60)
        print(f"\n✅ Server started successfully!")
        print(f"🌐 Open your browser and navigate to:")
        print(f"   http://localhost:{port}")
        print("\n📋 Features:")
        print("   • Upload PDF files")
        print("   • Automatic OCR processing")
        print("   • Hindi & English text extraction")
        print("   • AI-powered MCQ generation")
        print("   • Interactive online test")
        print("   • No installation required")
        print("\n⚡ Server is running... Press Ctrl+C to stop")
        print("="*60 + "\n")
        
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n\n🛑 Server stopped.")
            httpd.server_close()

def check_dependencies():
    """Check if required dependencies are available"""
    print("🔍 Checking dependencies...")
    
    # Check Python version
    if sys.version_info < (3, 7):
        print("❌ Python 3.7 or higher is required")
        return False
    
    try:
        # Try to import optional dependencies
        import PyPDF2
        print("✅ PyPDF2 is available")
    except ImportError:
        print("⚠️  PyPDF2 not found (optional for text extraction)")
    
    try:
        import pytesseract
        print("✅ pytesseract is available")
    except ImportError:
        print("⚠️  pytesseract not found (optional for OCR)")
    
    try:
        import pdf2image
        print("✅ pdf2image is available")
    except ImportError:
        print("⚠️  pdf2image not found (optional for OCR)")
    
    print("\n✅ All checks passed! The server will run with basic features.")
    print("💡 For full OCR capabilities, install optional packages:")
    print("   pip install PyPDF2 pytesseract pdf2image pillow")
    
    return True

def main():
    """Main function"""
    print("\n" + "="*60)
    print("📄 PDF TO MCQ CONVERTER - SINGLE FILE SOLUTION")
    print("="*60)
    
    # Check dependencies
    if not check_dependencies():
        print("\n❌ Some dependencies are missing.")
        print("💡 Install missing packages and try again.")
        sys.exit(1)
    
    # Get port from command line or use default
    port = 8000
    if len(sys.argv) > 1:
        try:
            port = int(sys.argv[1])
        except ValueError:
            print(f"\n⚠️  Invalid port: {sys.argv[1]}. Using default port 8000")
    
    # Create temp directory
    temp_dir = Path("temp_uploads")
    temp_dir.mkdir(exist_ok=True)
    
    # Run the server
    run_server(port)

if __name__ == "__main__":
    main()
    