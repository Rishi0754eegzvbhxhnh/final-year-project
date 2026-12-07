import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Badge } from "@/components/ui/badge";
import { Separator } from "@/components/ui/separator";
import { 
  Globe, 
  Database, 
  Radio, 
  Brain, 
  AlertTriangle, 
  Cpu,
  FileCode,
  Layers,
  GitBranch,
  Package
} from "lucide-react";

export default function ModuleArchitecture() {
  const modules = [
    {
      id: "web",
      icon: Globe,
      title: "Web and Field Probe",
      color: "text-blue-600",
      bgColor: "bg-blue-50",
      description: "React web app, phone probe (PWA), coverage map, complaint screens and operator desk",
      subModules: [
        { name: "Coverage Map", file: "CoverageMap.tsx", description: "Live hexagon-based coverage visualization with heatmaps" },
        { name: "Operator Desk", file: "OperatorDesk.tsx", description: "Network engineer complaint management interface" },
        { name: "Phone Probe", file: "probe/ProbeApp.tsx", description: "PWA for field measurements with offline queue" },
        { name: "Complaint Screens", file: "MyComplaints.tsx", description: "User complaint tracking and verification" },
        { name: "Dashboard", file: "Dashboard.tsx", description: "Analytics and metrics overview" },
      ],
      keyFiles: [
        "App.tsx - Main router and lazy loading",
        "useProbe.ts - Phone measurement hook with offline sync",
        "api.ts - Axios API client with JWT interceptors",
        "components/map/ - Leaflet map components",
        "components/complaints/ - Complaint UI components"
      ],
      technologies: ["React 18", "TypeScript", "Vite", "TanStack Query", "Leaflet", "PWA"]
    },
    {
      id: "api",
      icon: Database,
      title: "API and Access",
      color: "text-green-600",
      bgColor: "bg-green-50",
      description: "FastAPI application, ingest and product endpoints, authentication, database and runtime settings",
      subModules: [
        { name: "FastAPI Application", file: "main.py", description: "ASGI application with CORS and middleware" },
        { name: "Ingest Endpoints", file: "api/ingest.py", description: "Batch reading upload from devices" },
        { name: "Authentication", file: "api/auth.py", description: "JWT + Google OAuth login/register" },
        { name: "Database Layer", file: "core/db.py", description: "SQLAlchemy engine and session management" },
        { name: "Security", file: "core/security.py", description: "JWT tokens, password hashing, API keys" },
      ],
      keyFiles: [
        "main.py - FastAPI app with lifespan management",
        "api/ - 12 API route modules",
        "core/config.py - Environment variable configuration",
        "core/security.py - JWT and password hashing",
        "models/ - 6 SQLAlchemy ORM models"
      ],
      technologies: ["FastAPI", "SQLAlchemy 2", "Pydantic 2", "SQLite/PostgreSQL", "JWT"]
    },
    {
      id: "readings",
      icon: Radio,
      title: "Readings and Coverage",
      color: "text-purple-600",
      bgColor: "bg-purple-50",
      description: "Reading ingestion, coverage queries, carrier lookup and live event stream",
      subModules: [
        { name: "Reading Ingestion", file: "services/ingest.py", description: "Process and classify incoming readings" },
        { name: "Coverage Queries", file: "api/coverage.py", description: "Hexagon zones, heat points, live points" },
        { name: "Carrier Lookup", file: "services/carrier.py", description: "ASN-based operator identification" },
        { name: "Live Events", file: "services/events.py", description: "SSE stream for real-time updates" },
        { name: "Zone State", file: "models/zone.py", description: "Per-zone aggregated state" },
      ],
      keyFiles: [
        "services/ingest.py - Reading pipeline with hooks",
        "api/coverage.py - GeoJSON hex zones and heat",
        "services/carrier.py - 458K ASN ranges preloaded",
        "services/events.py - Server-sent events",
        "models/reading.py - Reading model with indexes"
      ],
      technologies: ["H3 Hexagons", "Pandas", "GeoJSON", "SSE", "SQLite Indexes"]
    },
    {
      id: "models",
      icon: Brain,
      title: "Models and Suggestions",
      color: "text-orange-600",
      bgColor: "bg-orange-50",
      description: "Zone classifier, signal ranges, model training, better-signal suggestions and analytics",
      subModules: [
        { name: "Zone Classifier", file: "ml/mlp.py", description: "PyTorch MLP (83.5% accuracy, 3-class)" },
        { name: "Radio Estimate", file: "ml/train_throughput_model.py", description: "XGBoost speed-to-radio estimator" },
        { name: "Signal Predictor", file: "ml/gp.py", description: "Gaussian Process interpolation" },
        { name: "Model Service", file: "ml/service.py", description: "Inference engine for all models" },
        { name: "Analytics", file: "api/analytics.py", description: "Model performance metrics" },
      ],
      keyFiles: [
        "ml/train_all.py - Complete training pipeline",
        "ml/service.py - ModelService inference class",
        "ml/features.py - Feature engineering (30s windows)",
        "ml/signal_ranges.py - Documented thresholds",
        "models/ - Trained .joblib + .json files"
      ],
      technologies: ["PyTorch", "XGBoost", "Scikit-learn", "Joblib", "Gaussian Process"]
    },
    {
      id: "complaints",
      icon: AlertTriangle,
      title: "Complaints and Operations",
      color: "text-red-600",
      bgColor: "bg-red-50",
      description: "Zone state engine, complaint lifecycle, evidence bundle and notifications",
      subModules: [
        { name: "Zone Engine", file: "services/zone_engine.py", description: "Auto-detection and verification logic" },
        { name: "Complaint Service", file: "services/complaint_service.py", description: "Lifecycle state machine" },
        { name: "Evidence Builder", file: "services/evidence.py", description: "Freeze readings and build bundle" },
        { name: "Notifications", file: "services/notifier.py", description: "Email (SMTP) and Telegram alerts" },
        { name: "LLM Summaries", file: "services/llm.py", description: "Gemini-generated summaries" },
      ],
      keyFiles: [
        "services/zone_engine.py - Core detection engine",
        "services/complaint_service.py - State transitions",
        "services/evidence.py - Evidence freezing",
        "services/notifier.py - Multi-channel alerts",
        "models/complaint.py - Complaint + ComplaintEvent"
      ],
      technologies: ["State Machine", "SMTP", "Telegram Bot API", "Gemini API", "JSON Evidence"]
    },
    {
      id: "iot",
      icon: Cpu,
      title: "IoT Sensing",
      color: "text-cyan-600",
      bgColor: "bg-cyan-50",
      description: "ESP32 sensor node with GPS and flash buffer, or the built-in simulator",
      subModules: [
        { name: "ESP32 Firmware", file: "firmware/signalscout_node/", description: "Arduino C++ with GPS + BLE + Flash" },
        { name: "Simulator", file: "services/simulator_setup.py", description: "Virtual nodes for development" },
        { name: "Device Management", file: "api/devices.py", description: "Register and manage sensor nodes" },
        { name: "Background Tasks", file: "services/background.py", description: "Scheduled simulator reports" },
      ],
      keyFiles: [
        "firmware/ - ESP32 Arduino firmware",
        "services/simulator_setup.py - 3 virtual nodes",
        "api/devices.py - Device CRUD and pairing",
        "models/device.py - Device model with API keys"
      ],
      technologies: ["ESP32", "Arduino", "TinyGPSPlus", "NimBLE", "LittleFS", "Python Simulator"]
    }
  ];

  const dataFlow = [
    { step: 1, from: "Phone/ESP32", to: "Ingest API", data: "Raw readings (GPS, signal, speed)" },
    { step: 2, from: "Ingest Pipeline", to: "ML Service", data: "Feature extraction" },
    { step: 3, from: "ML Service", to: "Database", data: "Classified readings (Strong/Weak/Dead)" },
    { step: 4, from: "Zone Engine", to: "Complaint Service", data: "Bad zone detection" },
    { step: 5, from: "Complaint Service", to: "Notifications", data: "Email + Telegram alerts" },
    { step: 6, from: "Database", to: "Coverage API", data: "Aggregated hex zones" },
    { step: 7, from: "Coverage API", to: "Frontend", data: "GeoJSON + heatmap data" },
  ];

  const fileStructure = {
    frontend: [
      "src/",
      "├── App.tsx",
      "├── main.tsx",
      "├── pages/",
      "│   ├── Landing.tsx",
      "│   ├── Dashboard.tsx",
      "│   ├── CoverageMap.tsx",
      "│   ├── Analytics.tsx",
      "│   ├── MyComplaints.tsx",
      "│   ├── auth/",
      "│   │   ├── Login.tsx",
      "│   │   └── Register.tsx",
      "│   ├── desk/",
      "│   │   └── OperatorDesk.tsx",
      "│   └── probe/",
      "│       └── ProbeApp.tsx",
      "├── components/",
      "│   ├── map/",
      "│   ├── complaints/",
      "│   ├── charts/",
      "│   └── ui/",
      "└── lib/",
      "    ├── api.ts",
      "    ├── auth.tsx",
      "    └── utils.ts"
    ],
    backend: [
      "app/",
      "├── main.py",
      "├── api/",
      "│   ├── auth.py",
      "│   ├── coverage.py",
      "│   ├── complaints.py",
      "│   ├── readings.py",
      "│   ├── ingest.py",
      "│   ├── devices.py",
      "│   ├── ml.py",
      "│   ├── suggest.py",
      "│   ├── analytics.py",
      "│   └── admin.py",
      "├── models/",
      "│   ├── user.py",
      "│   ├── device.py",
      "│   ├── reading.py",
      "│   ├── zone.py",
      "│   ├── complaint.py",
      "│   └── misc.py",
      "├── ml/",
      "│   ├── service.py",
      "│   ├── features.py",
      "│   ├── signal_ranges.py",
      "│   ├── calibration.py",
      "│   └── gp.py",
      "├── services/",
      "│   ├── zone_engine.py",
      "│   ├── complaint_service.py",
      "│   ├── evidence.py",
      "│   ├── ingest.py",
      "│   ├── notifier.py",
      "│   └── carrier.py",
      "└── core/",
      "    ├── config.py",
      "    ├── db.py",
      "    ├── security.py",
      "    └── logging.py"
    ]
  };

  return (
    <div className="container mx-auto p-6 space-y-8">
      <div className="space-y-2">
        <h1 className="text-4xl font-bold tracking-tight">SignalScout Architecture</h1>
        <p className="text-muted-foreground text-lg">
          Modular structure of the mobile network coverage analysis platform
        </p>
      </div>

      <Tabs defaultValue="overview" className="space-y-6">
        <TabsList className="grid w-full grid-cols-4">
          <TabsTrigger value="overview">Overview</TabsTrigger>
          <TabsTrigger value="modules">Modules</TabsTrigger>
          <TabsTrigger value="dataflow">Data Flow</TabsTrigger>
          <TabsTrigger value="structure">File Structure</TabsTrigger>
        </TabsList>

        <TabsContent value="overview" className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Layers className="h-5 w-5" />
                System Architecture
              </CardTitle>
              <CardDescription>
                SignalScout is built with a modular architecture separating concerns across 6 main modules
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {modules.map((module) => {
                  const Icon = module.icon;
                  return (
                    <Card key={module.id} className="hover:shadow-lg transition-shadow">
                      <CardHeader className={`${module.bgColor} space-y-2`}>
                        <div className="flex items-center gap-2">
                          <Icon className={`h-6 w-6 ${module.color}`} />
                          <CardTitle className="text-lg">{module.title}</CardTitle>
                        </div>
                      </CardHeader>
                      <CardContent className="pt-4">
                        <p className="text-sm text-muted-foreground">{module.description}</p>
                        <div className="mt-3 flex flex-wrap gap-1">
                          {module.technologies.slice(0, 3).map((tech) => (
                            <Badge key={tech} variant="secondary" className="text-xs">
                              {tech}
                            </Badge>
                          ))}
                          {module.technologies.length > 3 && (
                            <Badge variant="outline" className="text-xs">
                              +{module.technologies.length - 3}
                            </Badge>
                          )}
                        </div>
                      </CardContent>
                    </Card>
                  );
                })}
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Package className="h-5 w-5" />
                Technology Stack
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div>
                  <h3 className="font-semibold mb-3 flex items-center gap-2">
                    <Globe className="h-4 w-4 text-blue-600" />
                    Frontend
                  </h3>
                  <ul className="space-y-2 text-sm text-muted-foreground">
                    <li>• React 18 with TypeScript</li>
                    <li>• Vite for fast builds</li>
                    <li>• TanStack Query for state</li>
                    <li>• Tailwind CSS + Radix UI</li>
                    <li>• Leaflet for maps</li>
                    <li>• PWA with offline support</li>
                  </ul>
                </div>
                <div>
                  <h3 className="font-semibold mb-3 flex items-center gap-2">
                    <Database className="h-4 w-4 text-green-600" />
                    Backend
                  </h3>
                  <ul className="space-y-2 text-sm text-muted-foreground">
                    <li>• Python 3.11 + FastAPI</li>
                    <li>• SQLAlchemy 2 ORM</li>
                    <li>• PyTorch + XGBoost + Scikit-learn</li>
                    <li>• H3 hexagon indexing</li>
                    <li>• JWT authentication</li>
                    <li>• SQLite/PostgreSQL database</li>
                  </ul>
                </div>
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="modules" className="space-y-6">
          {modules.map((module) => {
            const Icon = module.icon;
            return (
              <Card key={module.id}>
                <CardHeader className={module.bgColor}>
                  <CardTitle className="flex items-center gap-2">
                    <Icon className={`h-6 w-6 ${module.color}`} />
                    {module.title}
                  </CardTitle>
                  <CardDescription>{module.description}</CardDescription>
                </CardHeader>
                <CardContent className="pt-6 space-y-6">
                  <div>
                    <h3 className="font-semibold mb-3">Sub-Modules</h3>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                      {module.subModules.map((sub) => (
                        <div key={sub.file} className="border rounded-lg p-3 space-y-1">
                          <div className="flex items-center gap-2">
                            <FileCode className="h-4 w-4 text-muted-foreground" />
                            <span className="font-medium text-sm">{sub.name}</span>
                          </div>
                          <code className="text-xs text-muted-foreground block">{sub.file}</code>
                          <p className="text-xs text-muted-foreground">{sub.description}</p>
                        </div>
                      ))}
                    </div>
                  </div>

                  <Separator />

                  <div>
                    <h3 className="font-semibold mb-3">Key Files</h3>
                    <ul className="space-y-2">
                      {module.keyFiles.map((file) => (
                        <li key={file} className="text-sm text-muted-foreground flex items-start gap-2">
                          <GitBranch className="h-4 w-4 mt-0.5 flex-shrink-0" />
                          <span>{file}</span>
                        </li>
                      ))}
                    </ul>
                  </div>

                  <Separator />

                  <div>
                    <h3 className="font-semibold mb-3">Technologies</h3>
                    <div className="flex flex-wrap gap-2">
                      {module.technologies.map((tech) => (
                        <Badge key={tech} variant="secondary">
                          {tech}
                        </Badge>
                      ))}
                    </div>
                  </div>
                </CardContent>
              </Card>
            );
          })}
        </TabsContent>

        <TabsContent value="dataflow" className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>Data Flow Pipeline</CardTitle>
              <CardDescription>
                How data flows through the system from device to visualization
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                {dataFlow.map((flow, idx) => (
                  <div key={flow.step}>
                    <div className="flex items-center gap-4">
                      <Badge variant="outline" className="w-8 h-8 flex items-center justify-center rounded-full">
                        {flow.step}
                      </Badge>
                      <div className="flex-1 border rounded-lg p-4">
                        <div className="flex items-center justify-between">
                          <span className="font-medium">{flow.from}</span>
                          <span className="text-muted-foreground">→</span>
                          <span className="font-medium">{flow.to}</span>
                        </div>
                        <p className="text-sm text-muted-foreground mt-1">{flow.data}</p>
                      </div>
                    </div>
                    {idx < dataFlow.length - 1 && (
                      <div className="ml-4 h-8 w-0.5 bg-border" />
                    )}
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Reading Classification Flow</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-3 font-mono text-sm">
                <div className="border-l-4 border-blue-500 pl-4 py-2">
                  <div className="font-semibold">1. Device Measurement</div>
                  <div className="text-muted-foreground">Phone/ESP32 captures GPS, signal metrics, speed test</div>
                </div>
                <div className="border-l-4 border-green-500 pl-4 py-2">
                  <div className="font-semibold">2. Batch Upload</div>
                  <div className="text-muted-foreground">POST /api/ingest with device API key</div>
                </div>
                <div className="border-l-4 border-purple-500 pl-4 py-2">
                  <div className="font-semibold">3. Feature Engineering</div>
                  <div className="text-muted-foreground">30-second rolling windows, domain-specific features</div>
                </div>
                <div className="border-l-4 border-orange-500 pl-4 py-2">
                  <div className="font-semibold">4. ML Classification</div>
                  <div className="text-muted-foreground">PyTorch MLP - Strong/Weak/Dead + confidence</div>
                </div>
                <div className="border-l-4 border-red-500 pl-4 py-2">
                  <div className="font-semibold">5. Zone Aggregation</div>
                  <div className="text-muted-foreground">H3 hexagon grouping, bad_share calculation</div>
                </div>
                <div className="border-l-4 border-cyan-500 pl-4 py-2">
                  <div className="font-semibold">6. Auto-Complaint</div>
                  <div className="text-muted-foreground">If bad_share &gt; 0.7 for 15+ minutes - register complaint</div>
                </div>
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="structure" className="space-y-6">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <Card>
              <CardHeader>
                <CardTitle>Frontend Structure</CardTitle>
                <CardDescription>frontend/</CardDescription>
              </CardHeader>
              <CardContent>
                <pre className="text-xs font-mono bg-muted p-4 rounded-lg overflow-x-auto">
                  {fileStructure.frontend.join('\n')}
                </pre>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Backend Structure</CardTitle>
                <CardDescription>backend/</CardDescription>
              </CardHeader>
              <CardContent>
                <pre className="text-xs font-mono bg-muted p-4 rounded-lg overflow-x-auto">
                  {fileStructure.backend.join('\n')}
                </pre>
              </CardContent>
            </Card>
          </div>

          <Card>
            <CardHeader>
              <CardTitle>Project Root Structure</CardTitle>
            </CardHeader>
            <CardContent>
              <pre className="text-xs font-mono bg-muted p-4 rounded-lg overflow-x-auto">{`SignalScout/
├── frontend/           # React TypeScript app
├── backend/            # FastAPI Python app
├── ml/                 # Model training scripts
├── models/             # Trained models (.joblib)
├── data/               # SQLite database + datasets
├── firmware/           # ESP32 Arduino firmware
├── notebooks/          # Jupyter analysis notebooks
├── experiments/        # Training run outputs
├── docs/               # Documentation (11 markdown files)
├── scripts/            # Utility scripts
├── tools/              # External tools (cloudflared)
├── logs/               # Application logs
├── docker-compose.yml  # Docker orchestration
├── Dockerfile          # Production Docker image
├── netlify.toml        # Netlify deployment config
├── .env.example        # Environment variable template
└── README.md           # Project documentation`}</pre>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  );
}
