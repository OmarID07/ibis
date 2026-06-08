# -*- coding: utf-8 -*-
"""
/***************************************************************************
 QGIS Full Motion Video (FMV)
                                 A QGIS plugin

 Analyze and manage georeferenced video data in your maps

                             -------------------
        begin                : 2018-03-13
        copyright            : (C) 2018 All4Gis.
        email                : franka1986@gmail.com
 ***************************************************************************/

/***************************************************************************
 *                                                                         *
 *   This program is free software; you can redistribute it and/or modify  *
 *   it under the terms of the GNU General Public License as published by  *
 *   the Free Software Foundation; either version 2 of the License, or     *
 #   any later version.                                                    *
 *                                                                         *
 ***************************************************************************/
"""
import os.path
from configparser import ConfigParser
from os.path import dirname, abspath

from qgis.PyQt.QtCore import (QSettings,
                              QCoreApplication,
                              QTranslator,
                              qVersion,
                              QThread,
                              Qt)
from qgis.PyQt.QtGui import QIcon
from qgis.PyQt.QtWidgets import QAction, QHBoxLayout, QSizePolicy
from QGIS_FMV.about.QgsFmvAbout import FmvAbout
from QGIS_FMV.manager.QgsManager import FmvManager
from QGIS_FMV.utils.QgsFmvLog import log
from QGIS_FMV.utils.QgsUtils import QgsUtils as qgsu
from qgis.core import QgsApplication

try:
    from pydevd import *
except ImportError:
    None


class Fmv:
    """ Main Class """

    def __init__(self, iface):
        """ Contructor """
        self.run_once = False
        self.iface = iface
        log.initLogging()
        
        # Load settings from settings.ini
        self.plugin_dir = os.path.dirname(__file__)
        self._load_settings()
        
        threadcount = QThread.idealThreadCount()
        # use all available cores and parallel rendering
        QgsApplication.setMaxThreads(threadcount)
        QSettings().setValue("/qgis/parallel_rendering", True)
        # OpenCL acceleration
        QSettings().setValue("/core/OpenClEnabled", True)

        localeSetting = QSettings().value("locale//userLocale")
        if localeSetting:
            locale = localeSetting[0:2]
            localePath = os.path.join(
                self.plugin_dir, 'i18n', 'qgisfmv_{}.qm'.format(locale))
            if os.path.exists(localePath):
                self.translator = QTranslator()
                self.translator.load(localePath)

                if qVersion() > '5.0.0':
                    QCoreApplication.installTranslator(self.translator)

        self._FMVManager = None
        
    def _load_settings(self):
        """Load settings from settings.ini file"""
        try:
            settings_path = os.path.join(self.plugin_dir, 'settings.ini')
            if os.path.exists(settings_path):
                parser = ConfigParser()
                parser.read(settings_path)
                
                # Store all settings as instance variables
                self.settings = {}
                
                # GENERAL settings
                if 'GENERAL' in parser:
                    self.settings['dtm_file'] = parser['GENERAL'].get('dtm_file', '')
                    self.settings['dtm_buffer_size'] = int(parser['GENERAL'].get('dtm_buffer_size', '2000'))
                    self.settings['reverse_geocoding_url'] = parser['GENERAL'].get('reverse_geocoding_url', '')
                    self.settings['ffmpeg'] = parser['GENERAL'].get('ffmpeg', '')
                    self.settings['min_buffer_size'] = int(parser['GENERAL'].get('min_buffer_size', '5'))
                
                # LAYERS settings
                if 'LAYERS' in parser:
                    self.settings['platform_lyr'] = parser['LAYERS'].get('platform_lyr', 'Platform')
                    self.settings['beams_lyr'] = parser['LAYERS'].get('beams_lyr', 'Beams')
                    self.settings['footprint_lyr'] = parser['LAYERS'].get('footprint_lyr', 'Footprint')
                    self.settings['trajectory_lyr'] = parser['LAYERS'].get('trajectory_lyr', 'Trajectory')
                    self.settings['framecenter_lyr'] = parser['LAYERS'].get('framecenter_lyr', 'Frame Center')
                    self.settings['frameaxis_lyr'] = parser['LAYERS'].get('frameaxis_lyr', 'Frame Axis')
                    self.settings['point_lyr'] = parser['LAYERS'].get('point_lyr', 'Drawings Point')
                    self.settings['line_lyr'] = parser['LAYERS'].get('line_lyr', 'Drawings Line')
                    self.settings['polygon_lyr'] = parser['LAYERS'].get('polygon_lyr', 'Drawings Polygon')
                    self.settings['epsg'] = parser['LAYERS'].get('epsg', 'EPSG:4326')
                    self.settings['frames_g'] = parser['LAYERS'].get('frames_g', 'FMV Georeferenced Frames')
                
                # FILES settings
                if 'FILES' in parser:
                    self.settings['exts'] = parser['FILES'].get('exts', '')
                
                log.info("Settings loaded successfully from settings.ini")
            else:
                log.warning(f"settings.ini not found at {settings_path}")
                self.settings = {}
        except Exception as e:
            log.error(f"Error loading settings: {str(e)}")
            self.settings = {}
        
    def initGui(self):
        ''' FMV Action '''
        self.actionFMV = QAction(QIcon(":/imgFMV/images/icon.png"),
                                 "FMV", self.iface.mainWindow(),
                                 triggered=self.run)
        
        self.iface.registerMainWindowAction(
            self.actionFMV, qgsu.SetShortcutForPluginFMV(u"FMV"))
        self.iface.addToolBarIcon(self.actionFMV)
        self.iface.addPluginToMenu(QCoreApplication.translate(
            "QgsFmv", "Full Motion Video (FMV)"), self.actionFMV)

        ''' About Action '''
        self.actionAbout = QAction(QIcon(":/imgFMV/images/Information.png"),
                                   u"FMV About", self.iface.mainWindow(),
                                   triggered=self.About)
        self.iface.registerMainWindowAction(
            self.actionAbout, qgsu.SetShortcutForPluginFMV(u"FMV About", "Alt+A"))
        self.iface.addPluginToMenu(QCoreApplication.translate(
            "QgsFmv", "Full Motion Video (FMV)"), self.actionAbout)

    def unload(self):
        ''' Unload Plugin '''
        self.iface.removePluginMenu(QCoreApplication.translate(
            "QgsFmv", "Full Motion Video (FMV)"), self.actionFMV)
        self.iface.removePluginMenu(QCoreApplication.translate(
            "QgsFmv", "Full Motion Video (FMV)"), self.actionAbout)
        self.iface.removeToolBarIcon(self.actionFMV)
        log.removeLogging()

    def About(self):
        ''' Show About Dialog '''
        self.About = FmvAbout()
        self.About.setWindowFlags(Qt.Window | Qt.WindowCloseButtonHint)
        self.About.exec_()

    def run(self):
        ''' Run method '''
        if self._FMVManager is None and not self.run_once:
            self.run_once = True
            self.CreateDockWidget()
    
    def CreateDockWidget(self):
        ''' Create Manager Video QDockWidget '''                 
        self._FMVManager = FmvManager(self.iface)
        self.iface.addDockWidget(Qt.BottomDockWidgetArea, self._FMVManager)