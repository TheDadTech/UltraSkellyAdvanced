const connection = document.querySelector("#connection");
const versionPill = document.querySelector("#version-pill");
const updateAvailableBadge = document.querySelector("#update-available-badge");
const topConnectSkelly = document.querySelector("#top-connect-skelly");
const topConnectResult = document.querySelector("#top-connect-result");
const headerPropStatus = document.querySelector("#header-prop-status");
const headerSpeakerStatus = document.querySelector("#header-speaker-status");
const headerSpeakerLabel = document.querySelector("#header-speaker-label");
const headerDacStatus = document.querySelector("#header-dac-status");
const headerAiStatus = document.querySelector("#header-ai-status");
const statusLights = {
  pi: document.querySelector("#pi-status-light"),
  prop: document.querySelector("#prop-status-light"),
  speaker: document.querySelector("#speaker-status-light"),
  dac: document.querySelector("#dac-status-light"),
  ai: document.querySelector("#ai-status-light"),
};
const operationSettingsForm = document.querySelector("#operation-settings-form");
const skellyName = document.querySelector("#skelly-name");
const personalityPills = Array.from(document.querySelectorAll(".personality-pill[data-personality]"));
const customPersonalitySetting = document.querySelector("#custom-personality-setting");
const customPersonality = document.querySelector("#custom-personality");
const savePersonality = document.querySelector("#save-personality");
const personalityResult = document.querySelector("#personality-result");
let personalityDirty = false;
const hardwareProfile = document.querySelector("#hardware-profile");
const defaultOperationMode = document.querySelector("#default-operation-mode");
const autoStartOperation = document.querySelector("#auto-start-operation");
const allowFppOverride = document.querySelector("#allow-fpp-override");
const fppOverrideSetting = document.querySelector("#fpp-override-setting");
const operationProfileState = document.querySelector("#profile-state");
const operationSettingsResult = document.querySelector("#operation-settings-result");
const operationReady = document.querySelector("#operation-ready");
const operationSteps = document.querySelector("#operation-steps");
const operationResult = document.querySelector("#operation-result");
const stopOperation = document.querySelector("#stop-operation");
const setupDeviceName = document.querySelector("#setup-device-name");
const setupDeviceDetails = document.querySelector("#setup-device-details");
const setupDeviceStatus = document.querySelector("#setup-device-status");
const startDefaultOperation = document.querySelector("#start-default-operation");
const setupStartDescription = document.querySelector("#setup-start-description");
const setupStartResult = document.querySelector("#setup-start-result");
const firstRunDiscovery = document.querySelector("#first-run-discovery");
const setupDeviceSelect = document.querySelector("#setup-device-select");
const setupConnectDevice = document.querySelector("#setup-connect-device");
const setupRescanDevice = document.querySelector("#setup-rescan-device");
const setupDiscoveryResult = document.querySelector("#setup-discovery-result");
const forgetSkelly = document.querySelector("#forget-skelly");
const forgetSkellyDialog = document.querySelector("#forget-skelly-dialog");
const confirmForgetSkelly = document.querySelector("#confirm-forget-skelly");
const forgetSkellyResult = document.querySelector("#forget-skelly-result");
const speakerVolume = document.querySelector("#speaker-volume");
const speakerVolumeValue = document.querySelector("#speaker-volume-value");
const speakerVolumeResult = document.querySelector("#speaker-volume-result");
const mediaLibrary = document.querySelector("#media-library");
const mediaResult = document.querySelector("#media-result");
const refreshMedia = document.querySelector("#refresh-media");
const addMedia = document.querySelector("#add-media");
const mediaFileInput = document.querySelector("#media-file-input");
const mediaFilter = document.querySelector("#media-filter");
const mediaUploadProgress = document.querySelector("#media-upload-progress");
const mediaUploadProgressName = document.querySelector("#media-upload-progress-name");
const mediaUploadProgressPercent = document.querySelector("#media-upload-progress-percent");
const mediaUploadProgressBar = document.querySelector("#media-upload-progress-bar");
const mediaUploadProgressPhase = document.querySelector("#media-upload-progress-phase");
let mediaUploadPollTimer = null;
const mediaEditor = document.querySelector("#media-editor");
const mediaEditorForm = document.querySelector("#media-editor-form");
const mediaEditorResult = document.querySelector("#media-editor-result");
const showSkellyMedia = document.querySelector("#show-skelly-media");
const showPiMedia = document.querySelector("#show-pi-media");
const skellyMediaPanel = document.querySelector("#skelly-media-panel");
const piMediaPanel = document.querySelector("#pi-media-panel");
const piMediaLibrary = document.querySelector("#pi-media-library");
const piMediaResult = document.querySelector("#pi-media-result");
const refreshPiMedia = document.querySelector("#refresh-pi-media");
const addPiMedia = document.querySelector("#add-pi-media");
const piMediaFileInput = document.querySelector("#pi-media-file-input");
const piMediaFilter = document.querySelector("#pi-media-filter");
const piMediaUsage = document.querySelector("#pi-media-usage");
const piStorageFree = document.querySelector("#pi-storage-free");
const piMediaQuotaGb = document.querySelector("#pi-media-quota-gb");
const savePiMediaQuota = document.querySelector("#save-pi-media-quota");
const classicLibrarySection = document.querySelector("#classic-library-section");
const localBrainSection = document.querySelector("#local-brain-section");
const manualPropControls = document.querySelector("#manual-prop-controls");
const dacControllerSection = document.querySelector("#dac-controller-section");
const diagnostics = document.querySelector("#diagnostics");
const hardwareConnection = document.querySelector("#hardware-connection");
const hardwareDriver = document.querySelector("#hardware-driver");
const hardwareDevice = document.querySelector("#hardware-device");
const hardwareAddressReadout = document.querySelector("#hardware-address-readout");
const hardwareAddress = document.querySelector("#hardware-address");
const hardwareMotorSafety = document.querySelector("#hardware-motor-safety");
const hardwareDiscovery = document.querySelector("#hardware-discovery");
const hardwareEye = document.querySelector("#hardware-eye");
const hardwareMovement = document.querySelector("#hardware-movement");
const hardwareLiveMode = document.querySelector("#hardware-live-mode");
const hardwareResult = document.querySelector("#hardware-result");
const speakerConnection = document.querySelector("#speaker-connection");
const speakerDevice = document.querySelector("#speaker-device");
const speakerAddress = document.querySelector("#speaker-address");
const speakerConnect = document.querySelector("#speaker-connect");
const speakerDisconnect = document.querySelector("#speaker-disconnect");
const speakerResult = document.querySelector("#speaker-result");
const audioOutputSelect = document.querySelector("#audio-output-select");
const audioOutputStatus = document.querySelector("#audio-output-status");
const audioOutputNote = document.querySelector("#audio-output-note");
const audioOutputResult = document.querySelector("#audio-output-result");
const saveAudioOutput = document.querySelector("#save-audio-output");
const jawFollowSpeech = document.querySelector("#jaw-follow-speech");
const jawSyncOffset = document.querySelector("#jaw-sync-offset");
const jawSyncOffsetValue = document.querySelector("#jaw-sync-offset-value");
const jawMirrorLevel = document.querySelector("#jaw-mirror-level");
const jawMirrorLevelValue = document.querySelector("#jaw-mirror-level-value");
const muteSkellySpeakerOnExternal = document.querySelector("#mute-skelly-speaker-on-external");
const speakerMuteButton = document.querySelector("#speaker-mute-button");
const speakerMuteCue = document.querySelector("#speaker-mute-cue");
const externalBluetoothControls = document.querySelector("#external-bluetooth-controls");
const externalBluetoothDevice = document.querySelector("#external-bluetooth-device");
const externalBluetoothScan = document.querySelector("#external-bluetooth-scan");
const externalBluetoothPair = document.querySelector("#external-bluetooth-pair");
const externalBluetoothReconnect = document.querySelector("#external-bluetooth-reconnect");
const externalBluetoothForget = document.querySelector("#external-bluetooth-forget");
const externalBluetoothResult = document.querySelector("#external-bluetooth-result");
let audioOutputInteractionUntil = 0;
let externalBluetoothBusy = false;
let currentAudioRoute = null;

function holdAudioOutputSelection(ms = 6000) {
  audioOutputInteractionUntil = Math.max(audioOutputInteractionUntil, Date.now() + ms);
}

function audioOutputSelectionLocked() {
  return externalBluetoothBusy || Date.now() < audioOutputInteractionUntil;
}
const dacState = document.querySelector("#dac-state");
const dacTarget = document.querySelector("#dac-target");
const dacUniverse = document.querySelector("#dac-universe");
const dacPriority = document.querySelector("#dac-priority");
const dacChannels = document.querySelector("#dac-channels");
const dacPackets = document.querySelector("#dac-packets");
const dacOutput = document.querySelector("#dac-output");
const dacResult = document.querySelector("#dac-result");
const dacArm = document.querySelector("#dac-arm");
const dacRelease = document.querySelector("#dac-release");
const dacCenter = document.querySelector("#dac-center");
const dacJawOpen = document.querySelector("#dac-jaw-open");
const dacJawClose = document.querySelector("#dac-jaw-close");
const dacJawValue = document.querySelector("#dac-jaw-value");
const dacSliders = {
  tilt: document.querySelector("#dac-tilt"),
  yaw: document.querySelector("#dac-yaw"),
  pitch: document.querySelector("#dac-pitch"),
};
const dacValueOutputs = {
  tilt: document.querySelector("#dac-tilt-value"),
  yaw: document.querySelector("#dac-yaw-value"),
  pitch: document.querySelector("#dac-pitch-value"),
};
const elevenlabsKeyStatus = document.querySelector("#elevenlabs-key-status");
const elevenlabsResult = document.querySelector("#elevenlabs-result");
const updateVersion = document.querySelector("#update-version");
const updateResult = document.querySelector("#update-result");
const checkForUpdates = document.querySelector("#check-for-updates");
const downloadUpdate = document.querySelector("#download-update");
const installUpdate = document.querySelector("#install-update");
const rollbackUpdate = document.querySelector("#rollback-update");
const returnStableUpdate = document.querySelector("#return-stable-update");
const updateChannelBadge = document.querySelector("#update-channel-badge");
const updateChannelHelp = document.querySelector("#update-channel-help");
const enableBetaChannel = document.querySelector("#enable-beta-channel");
const useStableChannel = document.querySelector("#use-stable-channel");
let updateMonitorActive = false;
const cameraAvailability = document.querySelector("#camera-availability");
const cameraDevice = document.querySelector("#camera-device");
const cameraDeviceList = document.querySelector("#camera-device-list");
const cameraPresence = document.querySelector("#camera-presence");
const cameraFaces = document.querySelector("#camera-faces");
const cameraPeople = document.querySelector("#camera-people");
const cameraMotion = document.querySelector("#camera-motion");
const cameraFrame = document.querySelector("#camera-frame");
const cameraPlaceholder = document.querySelector("#camera-placeholder");
const cameraResult = document.querySelector("#camera-result");
const microphoneAvailability = document.querySelector("#microphone-availability");
const microphoneDevice = document.querySelector("#microphone-device");
const microphoneDeviceList = document.querySelector("#microphone-device-list");
const microphoneVoice = document.querySelector("#microphone-voice");
const microphoneLevel = document.querySelector("#microphone-level");
const microphonePeak = document.querySelector("#microphone-peak");
const microphoneMeter = document.querySelector("#microphone-meter");
const microphoneThreshold = document.querySelector("#microphone-threshold");
const microphoneWouldTrigger = document.querySelector("#microphone-would-trigger");
const microphoneThresholdMarker = document.querySelector("#microphone-threshold-marker");
const listeningSensitivity = document.querySelector("#listening-sensitivity");
const listeningSensitivityValue = document.querySelector("#listening-sensitivity-value");
const nagMode = document.querySelector("#nag-mode");
const nagDelay = document.querySelector("#nag-delay");
const nagDelayValue = document.querySelector("#nag-delay-value");
const nagCooldown = document.querySelector("#nag-cooldown");
const nagCooldownValue = document.querySelector("#nag-cooldown-value");
const nagMax = document.querySelector("#nag-max");
const nagMaxValue = document.querySelector("#nag-max-value");
const nagRequirePresence = document.querySelector("#nag-require-presence");
const nagUnattendedEnabled = document.querySelector("#nag-unattended-enabled");
const nagUnattendedInterval = document.querySelector("#nag-unattended-interval");
const nagUnattendedIntervalValue = document.querySelector("#nag-unattended-interval-value");
const triggerOnAudio = document.querySelector("#trigger-on-audio");
const triggerOnFace = document.querySelector("#trigger-on-face");
const cameraMountChoices = [...document.querySelectorAll('input[name="camera-mount"]')];
const triggerOnMotion = document.querySelector("#trigger-on-motion");
const triggerAudioDot = document.querySelector("#trigger-audio-dot");
const triggerFaceDot = document.querySelector("#trigger-face-dot");
const triggerMotionDot = document.querySelector("#trigger-motion-dot");
const triggerSourceResult = document.querySelector("#trigger-source-result");
const saveVisitorEngagement = document.querySelector("#save-visitor-engagement");
const visitorEngagementResult = document.querySelector("#visitor-engagement-result");
const microphonePlayback = document.querySelector("#microphone-playback");
const microphoneResult = document.querySelector("#microphone-result");
const speechModelStatus = document.querySelector("#speech-model-status");
const microphoneTranscript = document.querySelector("#microphone-transcript");
const transcriptionTime = document.querySelector("#transcription-time");
const transcribeMicrophone = document.querySelector("#transcribe-microphone");
const perceptionState = document.querySelector("#perception-state");
const perceptionPhase = document.querySelector("#perception-phase");
const interactionCue = document.querySelector("#interaction-cue");
const interactionCueTitle = document.querySelector("#interaction-cue-title");
const interactionCueHelp = document.querySelector("#interaction-cue-help");
const perceptionArmed = document.querySelector("#perception-armed");
const perceptionConfirmation = document.querySelector("#perception-confirmation");
const perceptionEventCount = document.querySelector("#perception-event-count");
const perceptionEvents = document.querySelector("#perception-events");
const perceptionResult = document.querySelector("#perception-result");
const startPerception = document.querySelector("#start-perception");
const stopPerception = document.querySelector("#stop-perception");
const brainAvailability = document.querySelector("#brain-availability");
const brainTestForm = document.querySelector("#brain-test-form");
const brainTestInput = document.querySelector("#brain-test-input");
const brainTestButton = document.querySelector("#brain-test-button");
const brainResult = document.querySelector("#brain-result");
const brainVoiceButton = document.querySelector("#brain-voice-button");
const brainResetButton = document.querySelector("#brain-reset-button");
const brainHeardText = document.querySelector("#brain-heard-text");
const operatorCameraFrame = document.querySelector("#operator-camera-frame");
const operatorCameraPlaceholder = document.querySelector("#operator-camera-placeholder");
const operatorCameraResult = document.querySelector("#operator-camera-result");
const gestureCapability = document.querySelector("#gesture-capability");
const helpModeToggle = document.querySelector("#help-mode-toggle");
const localVoiceDetails = document.querySelector("#local-voice-details");
const cloudVoiceDetails = document.querySelector("#cloud-voice-details");
const groqVoiceControls = document.querySelector("#groq-voice-controls");
const elevenlabsVoiceControls = document.querySelector("#elevenlabs-voice-controls");
const localCloudVoiceNote = document.querySelector("#local-cloud-voice-note");
const groqKeyDetails = document.querySelector("#groq-key-details");
const elevenlabsKeyDetails = document.querySelector("#elevenlabs-key-details");
const skellyConnectionsDetails = document.querySelector("#skelly-connections-details");
const skellyConnectionsSummary = document.querySelector("#skelly-connections-summary");
const wifiSettingsDetails = document.querySelector("#wifi-settings-details");
const wifiSummary = document.querySelector("#wifi-summary");
const gestureResult = document.querySelector("#gesture-result");
const operatorGestureButtons = [...document.querySelectorAll("[data-operator-gesture]")];
const stopOperatorGesture = document.querySelector("#stop-operator-gesture");
const manualCameraEnabled = document.querySelector("#manual-camera-enabled");
const manualMicrophoneEnabled = document.querySelector("#manual-microphone-enabled");
const manualVisitorIndicator = document.querySelector("#manual-visitor-indicator");
const providerState = document.querySelector("#provider-state");
const providerResult = document.querySelector("#provider-result");
const providerWarning = document.querySelector("#provider-warning");
const providerForm = document.querySelector("#provider-settings-form");
const brainProvider = document.querySelector("#brain-provider");
const voiceProvider = document.querySelector("#voice-provider");
const brainProviderHelp = document.querySelector("#brain-provider-help");
const voiceProviderHelp = document.querySelector("#voice-provider-help");
const localVoice = document.querySelector("#local-voice");
const localSpeed = document.querySelector("#local-speed");
const localPitch = document.querySelector("#local-pitch");
const localGap = document.querySelector("#local-gap");
const speakerPreroll = document.querySelector("#speaker-preroll");
const groqVoice = document.querySelector("#groq-voice");
const groqVoiceStyle = document.querySelector("#groq-voice-style");
const elevenlabsVoiceId = document.querySelector("#elevenlabs-voice-id");
const elevenlabsVoiceSelect = document.querySelector("#elevenlabs-voice-select");
const refreshElevenlabsAccount = document.querySelector("#refresh-elevenlabs-account");
const elevenlabsCreditBar = document.querySelector("#elevenlabs-credit-bar");
const elevenlabsCreditLabel = document.querySelector("#elevenlabs-credit-label");
const operateElevenlabsFuel = document.querySelector("#operate-elevenlabs-fuel");
const operateElevenlabsFuelValue = document.querySelector("#operate-elevenlabs-fuel-value");
const elevenlabsModel = document.querySelector("#elevenlabs-model");
const elevenlabsSpeed = document.querySelector("#elevenlabs-speed");
const elevenlabsVolume = document.querySelector("#elevenlabs-volume");
const jawActivity = document.querySelector("#jaw-activity");
const groqKeyStatus = document.querySelector("#groq-key-status");
const groqResult = document.querySelector("#groq-result");
const previewVoice = document.querySelector("#preview-voice");
const providerCustomPreset = document.querySelector("#provider-custom-preset");
const copyVoicePrompt = document.querySelector("#copy-voice-prompt");
const voiceDesignPrompt = document.querySelector("#voice-design-prompt");
const copyVoicePromptResult = document.querySelector("#copy-voice-prompt-result");
const onboardingDialog = document.querySelector("#onboarding-dialog");
const onboardingNetworkStep = document.querySelector("#onboarding-network-step");
const onboardingDisclaimerStep = document.querySelector("#onboarding-disclaimer-step");
const onboardingWifiSelect = document.querySelector("#onboarding-wifi-select");
const onboardingWifiManual = document.querySelector("#onboarding-wifi-manual");
const onboardingWifiPassword = document.querySelector("#onboarding-wifi-password");
const onboardingNetworkResult = document.querySelector("#onboarding-network-result");
const onboardingAcceptCheck = document.querySelector("#onboarding-accept-check");
const onboardingAccept = document.querySelector("#onboarding-accept");
const onboardingDisclaimerResult = document.querySelector("#onboarding-disclaimer-result");
const setupWifiSelect = document.querySelector("#setup-wifi-select");
const setupWifiManual = document.querySelector("#setup-wifi-manual");
const setupWifiPassword = document.querySelector("#setup-wifi-password");
const setupWifiResult = document.querySelector("#setup-wifi-result");
const wifiModeStatus = document.querySelector("#wifi-mode-status");
const headerWifiStatus = document.querySelector("#header-wifi-status");
const headerNetworkLabel = document.querySelector("#header-network-label");
const wifiStatusLight = document.querySelector("#wifi-status-light");
const sshStatus = document.querySelector("#ssh-status");
const sshPassword = document.querySelector("#ssh-password");
const sshPersistent = document.querySelector("#ssh-persistent");
const sshResult = document.querySelector("#ssh-result");
const controllerPowerResult = document.querySelector("#controller-power-result");
let cameraObjectUrl = null;
let operatorCameraObjectUrl = null;
let brainBusy = false;
let currentControllerMode = "unknown";
let currentOperationSettings = null;
let currentOperationMode = "standby";
let currentMediaStatus = null;
let currentPiMediaStatus = null;
let manualCameraPolling = false;
let perceptionPollingIntervalMs = null;
let gestureRequestId = 0;
let operatorListenGestureAvailable = false;
let firstRunDiscoveryStarted = false;
let selectDashboardTab = () => {};

function applyHelpMode(enabled) {
  document.body.classList.toggle("help-mode-off", !enabled);
  if (helpModeToggle) {
    helpModeToggle.checked = enabled;
    const label = helpModeToggle.nextElementSibling;
    if (label) label.textContent = enabled ? "On" : "Off";
  }
}

function setupHelpMode() {
  let enabled = true;
  try { enabled = localStorage.getItem("skelly-help-mode") !== "off"; } catch {}
  applyHelpMode(enabled);
  helpModeToggle?.addEventListener("change", () => {
    enabled = helpModeToggle.checked;
    applyHelpMode(enabled);
    try { localStorage.setItem("skelly-help-mode", enabled ? "on" : "off"); } catch {}
  });
}

function renderVoiceProviderControls() {
  const provider = voiceProvider?.value || "local";
  if (localVoiceDetails) localVoiceDetails.hidden = provider !== "local";
  if (cloudVoiceDetails) cloudVoiceDetails.hidden = provider === "local";
  if (groqVoiceControls) groqVoiceControls.hidden = provider !== "groq";
  if (elevenlabsVoiceControls) elevenlabsVoiceControls.hidden = provider !== "elevenlabs";
  if (localCloudVoiceNote) localCloudVoiceNote.hidden = true;
  if (operateElevenlabsFuel) operateElevenlabsFuel.hidden = provider !== "elevenlabs";
}

function initializeDashboardTabs() {
  const panels = Object.fromEntries(
    [...document.querySelectorAll("[data-dashboard-panel]")].map((panel) => [
      panel.dataset.dashboardPanel,
      panel,
    ]),
  );
  const layout = {
    operate: [
      document.querySelector("#mode-launcher-section"),
      document.querySelector("#classic-library-section"),
      document.querySelector(".perception-monitor"),
      document.querySelector("#local-brain-section"),
      document.querySelector("#manual-prop-controls"),
    ],
    setup: [
      document.querySelector("#operation-preferences-section"),
      document.querySelector("#replace-skelly-section"),
      document.querySelector("#prop-controller-section"),
      document.querySelector("#wifi-settings-section"),
    ],
    voice: [
      document.querySelector("#ai-services-section"),
      document.querySelector("#elevenlabs-section"),
    ],
    diagnostics: [
      document.querySelector("#help-mode-section"),
      document.querySelector("#sensor-lab-section"),
      document.querySelector("#software-update-section"),
      document.querySelector("#maintenance-section"),
      document.querySelector("#diagnostics-section"),
      document.querySelector("#advanced-bluetooth-section"),
      document.querySelector("#dac-controller-section"),
      document.querySelector("#ssh-access-section"),
      document.querySelector("#controller-power-section"),
    ],
  };
  Object.entries(layout).forEach(([name, sections]) => {
    sections.filter(Boolean).forEach((section) => panels[name].append(section));
  });

  const tabs = [...document.querySelectorAll("[data-dashboard-tab]")];
  selectDashboardTab = function selectTab(name, { focus = false } = {}) {
    tabs.forEach((tab) => {
      const selected = tab.dataset.dashboardTab === name;
      tab.setAttribute("aria-selected", String(selected));
      tab.tabIndex = selected ? 0 : -1;
      if (selected && focus) tab.focus();
    });
    Object.entries(panels).forEach(([panelName, panel]) => {
      panel.hidden = panelName !== name;
    });
    try {
      localStorage.setItem("skelly-dashboard-tab", name);
    } catch {
      // Private browsing and hardened kiosk policies can disable local storage.
    }
  };

  tabs.forEach((tab, index) => {
    tab.addEventListener("click", () => selectDashboardTab(tab.dataset.dashboardTab));
    tab.addEventListener("keydown", (event) => {
      if (!["ArrowLeft", "ArrowRight"].includes(event.key)) return;
      event.preventDefault();
      const offset = event.key === "ArrowRight" ? 1 : -1;
      const next = tabs[(index + offset + tabs.length) % tabs.length];
      selectDashboardTab(next.dataset.dashboardTab, { focus: true });
    });
  });
  let saved = null;
  try {
    saved = localStorage.getItem("skelly-dashboard-tab");
  } catch {
    // The Operate tab remains the safe default when persistence is unavailable.
  }
  selectDashboardTab(panels[saved] ? saved : "operate");
}

setupHelpMode();
initializeDashboardTabs();

let operatorAuthorization = "";
let operatorLoginPending = null;
let finishOperatorLogin = null;
function requireOperatorSignIn() {
  if (!operatorLoginPending) {
    operatorLoginPending = new Promise((resolve) => { finishOperatorLogin = resolve; });
    document.querySelector("#operator-auth-result").textContent = "";
    document.querySelector("#operator-auth-dialog").showModal();
  }
  return operatorLoginPending;
}
async function fetchWithOperatorAuth(path, options = {}) {
  const send = () => fetch(path, {...options, headers: {"X-USA-Interactive-Auth": "1", ...options.headers, ...operatorAuthHeaders()}});
  let response = await send();
  if (response.status === 401 && /^\/api\/(?:backup\/|pi-media\/tts\/)/.test(path)) {
    operatorAuthorization = "";
    if (await requireOperatorSignIn()) response = await send();
  }
  return response;
}
function operatorAuthHeaders() { return operatorAuthorization ? {Authorization: operatorAuthorization} : {}; }
async function request(path, options = {}) {
  const response = await fetchWithOperatorAuth(path, options);
  const raw = await response.text();
  let body = {};
  if (raw) {
    try {
      body = JSON.parse(raw);
    } catch {
      body = { detail: raw.trim() || `Request failed (${response.status})` };
    }
  }
  if (!response.ok) throw new Error(body.detail || `Request failed (${response.status})`);
  return body;
}

function setStatusLight(light, state) {
  light.classList.remove("ok", "caution", "error", "off", "waiting");
  light.classList.add(state);
}

function updateModeVisibility(activeMode, profile) {
  const readyMode = ["classic", "ai", "manual"].includes(activeMode) ? activeMode : null;
  classicLibrarySection.hidden = document.querySelector("#lure-pi-media-dialog")?.open ? false : readyMode !== "classic";
  document.querySelector(".perception-monitor").hidden = readyMode !== "ai";
  localBrainSection.hidden = readyMode !== "manual";
  manualPropControls.hidden = readyMode !== "manual";
  dacControllerSection.hidden = true;
  document.querySelectorAll("[data-start-operation]").forEach((button) => {
    const selected = button.dataset.startOperation === activeMode;
    button.closest(".mode-card")?.classList.toggle("active", selected);
    button.disabled = activeMode === "starting" || selected;
  });
  stopOperation.disabled = !readyMode && activeMode !== "needs_attention";
  document.querySelector("#sensor-lab-section").hidden = false;
}

function operationModeName(mode) {
  return {
    classic: "The Lab",
    ai: "AI Mode",
    manual: "Operator Mode",
    idle: "Remain idle",
    standby: "standby",
    starting: "starting",
    needs_attention: "needs attention",
  }[mode] || String(mode).replaceAll("_", " ");
}

function renderFppOverrideAvailability(profile) {
  const available = profile === "dac";
  fppOverrideSetting.hidden = !available;
  allowFppOverride.disabled = !available;
  if (!available) allowFppOverride.checked = false;
}

function formatJawSyncOffset(value) {
  const offset = Number(value || 0);
  if (offset === 0) return "0 ms";
  return offset < 0 ? `Jaw sooner by ${Math.abs(offset)} ms` : `Audio sooner by ${offset} ms`;
}

function renderSpeakerMuteState() {
  if (!speakerMuteButton || !speakerMuteCue) return;
  const externalAutoMute = currentOperationSettings?.audio_output === "external_bluetooth"
    && currentOperationSettings?.mute_skelly_speaker_on_external !== false
    && currentAudioRoute?.active === "external_bluetooth";
  const actualMuted = Number(currentMediaStatus?.volume ?? speakerVolume?.value ?? 0) === 0;
  const muted = externalAutoMute || actualMuted;
  const fallbackActive = currentAudioRoute?.fallback_active === true;
  speakerMuteButton.textContent = externalAutoMute
    ? "Skelly Muted"
    : fallbackActive
      ? "Unmuted · Fallback"
      : (muted ? "Unmute" : "Mute");
  speakerMuteButton.classList.toggle("is-muted", muted);
  speakerMuteButton.setAttribute("aria-pressed", muted ? "true" : "false");
  speakerMuteCue.hidden = !(externalAutoMute || fallbackActive);
  if (fallbackActive) speakerMuteCue.textContent = "External unavailable: Skelly speaker is active for fallback.";
  else if (externalAutoMute) speakerMuteCue.textContent = "Muted because External Bluetooth is actively carrying speech.";
}

function renderOperation(operation) {
  const settings = operation.settings;
  currentOperationSettings = settings;
  currentOperationMode = operation.active_mode;
  schedulePerceptionPolling(currentOperationMode);
  if (document.activeElement !== skellyName) skellyName.value = settings.skelly_name || "Skelly";
  const savedPersonalityPool = Array.isArray(settings.personality_pool) && settings.personality_pool.length
    ? settings.personality_pool
    : [settings.personality || "classic"];
  if (!personalityDirty) {
    personalityPills.forEach((pill) => {
      const selected = savedPersonalityPool.includes(pill.dataset.personality);
      pill.classList.toggle("selected", selected);
      pill.setAttribute("aria-pressed", selected ? "true" : "false");
    });
    if (customPersonality && document.activeElement !== customPersonality) customPersonality.value = settings.custom_personality || "";
    if (customPersonalitySetting) customPersonalitySetting.hidden = !savedPersonalityPool.includes("custom");
  }
  if (document.activeElement !== hardwareProfile) hardwareProfile.value = settings.hardware_profile;
  if (document.activeElement !== defaultOperationMode) defaultOperationMode.value = settings.default_mode;
  autoStartOperation.checked = settings.auto_start === true && settings.default_mode !== "idle";
  autoStartOperation.disabled = settings.default_mode === "idle";
  allowFppOverride.checked = settings.allow_fpp_override;
  renderFppOverrideAvailability(settings.hardware_profile);
  manualCameraEnabled.checked = settings.manual_camera_enabled !== false;
  manualMicrophoneEnabled.checked = settings.manual_microphone_enabled !== false;
  if (document.activeElement !== listeningSensitivity) listeningSensitivity.value = settings.listening_sensitivity ?? 45;
  listeningSensitivityValue.textContent = listeningSensitivity.value;
  if (document.activeElement !== nagMode) nagMode.value = settings.nag_mode || "disabled";
  if (document.activeElement !== nagDelay) nagDelay.value = settings.nag_delay_seconds ?? 2;
  if (document.activeElement !== nagCooldown) nagCooldown.value = settings.nag_cooldown_seconds ?? 30;
  if (document.activeElement !== nagMax) nagMax.value = settings.nag_max_per_visitor ?? 2;
  nagRequirePresence.checked = settings.nag_require_presence !== false;
  nagUnattendedEnabled.checked = settings.nag_unattended_enabled === true;
  if (document.activeElement !== nagUnattendedInterval) {
    nagUnattendedInterval.value = settings.nag_unattended_interval_seconds ?? 120;
  }
  triggerOnAudio.checked = settings.trigger_on_audio !== false;
  triggerOnFace.checked = settings.trigger_on_face !== false;
  triggerOnMotion.checked = settings.trigger_on_motion !== false;
  cameraMountChoices.forEach((input) => { input.checked = input.value === (settings.camera_mount || "stationary"); });
  if (audioOutputSelect && document.activeElement !== audioOutputSelect && !audioOutputSelectionLocked()) {
    audioOutputSelect.value = settings.audio_output || "skelly";
  }
  if (jawFollowSpeech) jawFollowSpeech.checked = settings.jaw_follow_speech !== false;
  if (jawSyncOffset && document.activeElement !== jawSyncOffset) jawSyncOffset.value = settings.jaw_sync_offset_ms ?? -750;
  if (jawSyncOffsetValue) jawSyncOffsetValue.textContent = formatJawSyncOffset(jawSyncOffset?.value ?? 0);
  if (jawMirrorLevel && document.activeElement !== jawMirrorLevel) jawMirrorLevel.value = settings.jaw_mirror_level_percent ?? 100;
  if (jawMirrorLevelValue) jawMirrorLevelValue.textContent = `${jawMirrorLevel?.value ?? 100}%`;
  if (muteSkellySpeakerOnExternal) muteSkellySpeakerOnExternal.checked = settings.mute_skelly_speaker_on_external !== false;
  renderSpeakerMuteState();
  renderAudioOutputControls(settings);
  nagDelayValue.textContent = `${nagDelay.value}s`;
  nagCooldownValue.textContent = `${nagCooldown.value}s`;
  nagMaxValue.textContent = nagMax.value;
  nagUnattendedIntervalValue.textContent = formatLureInterval(nagUnattendedInterval.value);
  brainVoiceButton.disabled = !manualMicrophoneEnabled.checked;
  operationProfileState.textContent = settings.hardware_profile === "dac"
    ? "Standard Skelly"
    : "Standard Skelly";
  operationProfileState.classList.toggle("neutral", settings.hardware_profile !== "dac");
  document.querySelectorAll("[data-mode-card]").forEach((card) => {
    card.classList.toggle("featured", card.dataset.modeCard === settings.default_mode);
  });
  const defaultName = operationModeName(settings.default_mode);
  startDefaultOperation.textContent = settings.default_mode === "idle"
    ? "Remain idle"
    : `Start ${defaultName}`;
  setupStartDescription.textContent = settings.default_mode === "idle"
    ? "Leave all interaction and motor outputs safely released."
    : `Connect control, prepare the speaker and motors required by ${defaultName}, then begin.`;
  startDefaultOperation.disabled = settings.device_configured === false || operation.active_mode === "starting";
  operationReady.textContent = operation.ready
    ? `${operationModeName(operation.active_mode)} ready`
    : operationModeName(operation.active_mode);
  operationReady.classList.toggle("neutral", !operation.ready);
  operationSteps.replaceChildren();
  const steps = operation.steps?.length ? operation.steps : ["Select a mode to begin."];
  steps.forEach((step) => {
    const item = document.createElement("li");
    item.textContent = step;
    operationSteps.append(item);
  });
  if (operation.last_error) operationResult.textContent = operation.last_error;
  updateModeVisibility(operation.active_mode, settings.hardware_profile);
}

function renderStatus(body) {
  currentControllerMode = body.state.mode;
  elevenlabsKeyStatus.textContent = body.device.elevenlabs_key_configured ? "key saved" : "not saved";
  groqKeyStatus.textContent = body.device.groq_key_configured ? "key saved" : "not saved";
  connection.textContent = "online";
  const skellyVersion = body.hardware.connected
    ? (body.hardware.firmware_version || "XX")
    : "XX";
  versionPill.textContent = `Skelly ${skellyVersion} · USA ${body.version}`;
  versionPill.href = `https://github.com/TheDadTech/UltraSkellyAdvanced/releases/tag/v${body.version}`;
  setStatusLight(statusLights.pi, "ok");

  const selectedAudio = body.operation?.settings?.audio_output || "skelly";
  currentAudioRoute = body.audio_route || null;
  const externalSpeakerReady = Boolean(body.external_audio?.connected && body.external_audio?.sink_id);
  const skellySpeakerReady = Boolean(body.audio?.connected && body.audio?.sink_ready && body.audio?.sink_id);
  const systemSpeakerReady = selectedAudio === "system";
  const speakerReady = selectedAudio === "external_bluetooth"
    ? externalSpeakerReady
    : selectedAudio === "system"
      ? systemSpeakerReady
      : skellySpeakerReady;

  const propReady = Boolean(body.hardware?.connected);
  if (skellyConnectionsSummary) {
    skellyConnectionsSummary.textContent =
      `${propReady ? "Prop connected" : "Prop disconnected"} · ${speakerReady ? "Speaker ready" : "Speaker not ready"}`;
  }
  if (
    skellyConnectionsDetails &&
    propReady &&
    speakerReady &&
    !skellyConnectionsDetails.dataset.userOpened
  ) {
    skellyConnectionsDetails.open = false;
  }
  renderSpeakerMuteState();
  const profile = body.operation?.settings?.hardware_profile ?? "stock";
  headerDacStatus.textContent = profile === "dac"
    ? body.dac.transmitting ? "active" : body.dac.armed ? "armed" : "disarmed"
    : "stock control";
  setStatusLight(
    statusLights.dac,
    profile === "dac" ? (body.dac.armed ? "ok" : "off") : "ok",
  );
  topConnectSkelly.disabled = false;
  topConnectSkelly.dataset.connected = String(body.hardware.connected);
  topConnectSkelly.classList.toggle("disconnect", body.hardware.connected);
  topConnectSkelly.textContent = body.hardware.connected ? "Disconnect Skelly" : "Connect to Skelly";
  if (body.operation) {
    renderOperation(body.operation);
    const configured = body.operation.settings.device_configured !== false;
    const profileName = body.operation.settings.hardware_profile === "dac"
      ? "Standard Skelly"
      : "Standard Skelly";
    setupDeviceName.textContent = configured
      ? body.hardware.device_name || body.device.name || "Saved Skelly"
      : "No Skelly configured";
    setupDeviceDetails.textContent = configured
      ? `${profileName} · Speaker ${speakerReady ? "connected" : body.audio.paired ? "paired" : "not connected"}`
      : "Use Connect to Skelly in the header to choose a prop.";
    setupDeviceStatus.textContent = !configured
      ? "setup needed"
      : body.hardware.connected ? "ready to operate" : "saved · offline";
    setupDeviceStatus.classList.toggle("neutral", !configured || !body.hardware.connected);
    firstRunDiscovery.hidden = configured;
    if (!configured && !firstRunDiscoveryStarted) {
      firstRunDiscoveryStarted = true;
      selectDashboardTab("setup");
      window.setTimeout(() => discoverSetupDevices(), 150);
    }
  } else {
    operationResult.textContent = `The running Pi service is ${body.version}. Restart the updated service before using these controls.`;
    operationReady.textContent = "update required";
    document.querySelectorAll("[data-start-operation]").forEach((button) => { button.disabled = true; });
  }
  hardwareConnection.textContent = body.hardware.connected ? "prop connected" : "prop disconnected";
  hardwareConnection.classList.toggle("neutral", !body.hardware.connected);
  hardwareDriver.textContent = body.hardware.driver;
  hardwareDevice.textContent = body.hardware.device_name || "not selected";
  hardwareAddressReadout.textContent = body.hardware.address || "not selected";
  if (!hardwareAddress.value && body.hardware.address) hardwareAddress.value = body.hardware.address;
  hardwareEye.textContent = `${body.hardware.eye_icon} (${body.hardware.eye_index})`;
  hardwareMovement.textContent = body.hardware.movement.replaceAll("_", " ");
  hardwareMotorSafety.textContent = body.hardware.movement_armed ? "enabled" : "disabled";
  hardwareLiveMode.textContent = body.hardware.live_mode ? "on" : "off";
  document.querySelectorAll("[data-live-mode-command]").forEach((button) => {
    button.disabled = !body.hardware.connected;
  });
  document.querySelectorAll("[data-movement-command]").forEach((button) => {
    button.disabled = !body.hardware.connected || !body.hardware.movement_armed;
  });
  renderAudioStatus(body.audio, body.state.mode);

  const dac = body.dac;
  dacState.textContent = dac.transmitting ? "transmitting" : dac.armed ? "armed" : "disarmed";
  dacState.classList.toggle("neutral", !dac.transmitting);
  dacTarget.textContent = `${dac.target}:${dac.port}`;
  dacUniverse.textContent = String(dac.universe);
  dacPriority.textContent = `${dac.priority} at ${dac.fps} FPS`;
  dacChannels.textContent = `jaw ${dac.channels.jaw}, tilt ${dac.channels.tilt}, no ${dac.channels.yaw}, yes ${dac.channels.pitch}`;
  dacPackets.textContent = String(dac.packet_count);
  dacOutput.textContent = dac.transmitting ? "active" : "stopped";
  const dacControlsEnabled = dac.armed && body.state.mode !== "show_locked";
  const advancedGestures = profile === "dac";
  operatorListenGestureAvailable = advancedGestures && dac.armed && currentOperationMode === "manual";
  gestureCapability.textContent = advancedGestures
    ? dac.armed ? "advanced puppeteering ready" : "Start Operator Mode"
    : "Laugh available";
  gestureCapability.classList.toggle("neutral", !advancedGestures || !dac.armed);
  document.querySelectorAll(".gesture-dac").forEach((button) => {
    button.disabled = !advancedGestures || !dac.armed || currentOperationMode !== "manual";
    button.classList.toggle("requires-dac", !advancedGestures);
    button.title = advancedGestures
      ? ""
      : "Enable the Advanced DAC profile for precise head positioning";
  });
  operatorGestureButtons.filter((button) => !button.classList.contains("gesture-dac")).forEach((button) => {
    button.disabled = currentOperationMode !== "manual";
  });
  stopOperatorGesture.disabled = currentOperationMode !== "manual";
  Object.entries(dacSliders).forEach(([name, slider]) => {
    slider.disabled = !dacControlsEnabled;
    if (document.activeElement !== slider) slider.value = String(dac.values[name]);
    dacValueOutputs[name].textContent = slider.value;
  });
  dacJawValue.textContent = dac.values.jaw === 0 ? "closed (0)" : "open (255)";
  dacJawOpen.disabled = !dacControlsEnabled;
  dacJawClose.disabled = !dacControlsEnabled;
  dacCenter.disabled = !dacControlsEnabled;
  dacArm.disabled = dac.armed || body.state.mode === "show_locked";

  // 0.27 state-driven UI gets final authority after legacy rendering.
  window.USA?.status?.ingest(body);
}

function renderAudioStatus(audio, currentMode = currentControllerMode) {
  const available = Boolean(audio?.available);
  const connected = Boolean(audio?.connected);
  const sinkReady = Boolean(audio?.sink_ready && audio?.sink_id);
  if (connected && sinkReady) delete speakerResult.dataset.pairingError;
  if (!speakerResult.dataset.busy) speakerResult.textContent = speakerResult.dataset.pairingError || (audio?.last_error ? speakerPairingError(audio.last_error) : "") || (connected && sinkReady ? "Skelly speaker connected; audio sink ready." : connected ? "Speaker connected, but its Pi audio route is not ready yet." : "Skelly speaker disconnected.");
  renderSpeakerManagement(audio);
  speakerConnection.textContent = connected && sinkReady
    ? "connected + routed"
    : connected
      ? "connected (route audio)"
    : available
      ? "disconnected"
      : "unavailable";
  speakerConnection.classList.toggle("neutral", !connected || !sinkReady);
  speakerDevice.textContent = audio?.device_name || "not selected";
  speakerAddress.textContent = audio?.address || "not selected";
  const showLocked = currentMode === "show_locked";
  speakerConnect.disabled = !available || (connected && sinkReady) || showLocked;
  speakerDisconnect.disabled = !available || !connected || showLocked;
}

async function refreshAudioStatus() {
  const audio = await request("/api/audio/status");
  renderAudioStatus(audio);
  return audio;
}

async function refreshStatus() {
  try {
    renderStatus(await request("/api/status"));
  } catch (error) {
    connection.textContent = `Unable to reach the local service: ${error.message}`;
    setStatusLight(statusLights.pi, "error");
  }
}

function renderAvailability(element, available) {
  element.textContent = available ? "available" : "unavailable";
  element.classList.toggle("neutral", !available);
}

function renderDeviceInventory(listElement, devices, emptyText) {
  if (!listElement) return;
  listElement.replaceChildren();
  if (!Array.isArray(devices) || !devices.length) {
    const item = document.createElement("li");
    item.className = "muted";
    item.textContent = emptyText;
    listElement.append(item);
    return;
  }
  devices.forEach((device) => {
    const item = document.createElement("li");
    const label = document.createElement("span");
    label.textContent = device.name || device.device;
    item.append(label);
    if (device.active) {
      const active = document.createElement("strong");
      active.className = "driver-badge";
      active.textContent = "ACTIVE";
      item.append(" ", active);
    }
    if (device.device) {
      const detail = document.createElement("small");
      detail.className = "muted";
      detail.textContent = device.device;
      item.append(document.createElement("br"), detail);
    }
    listElement.append(item);
  });
}

function renderSensorStatus(body) {
  const camera = body.camera;
  const microphone = body.microphone;
  renderAvailability(cameraAvailability, camera.available);
  renderAvailability(microphoneAvailability, microphone.available);
  cameraDevice.textContent = camera.device;
  microphoneDevice.textContent = microphone.resolved_device || microphone.device;
  renderDeviceInventory(cameraDeviceList, camera.devices, "No camera devices detected.");
  renderDeviceInventory(microphoneDeviceList, microphone.devices, "No microphone devices detected.");
  cameraPresence.textContent = camera.analyzed
    ? (camera.presence_detected ? "detected" : "clear")
    : "not tested";
  const visitorDetected = Boolean(camera.analyzed && camera.presence_detected);
  manualVisitorIndicator.classList.toggle("detected", visitorDetected);
  manualVisitorIndicator.classList.toggle("clear", !visitorDetected);
  const visitorLight = manualVisitorIndicator.querySelector(".status-light");
  setStatusLight(visitorLight, visitorDetected ? "ok" : manualCameraEnabled.checked ? "off" : "error");
  manualVisitorIndicator.querySelector("strong").textContent = !manualCameraEnabled.checked
    ? "Camera disabled"
    : visitorDetected
      ? "Visitor detected"
      : "No visitor detected";
  cameraFaces.textContent = camera.face_count;
  cameraPeople.textContent = camera.person_count;
  cameraMotion.textContent = `${camera.motion_percent}%`;
  microphoneVoice.textContent = microphone.sampled
    ? (microphone.voice_active ? "detected" : "quiet")
    : "not tested";
  microphoneLevel.textContent = microphone.level_dbfs === null
    ? "—"
    : `${microphone.level_dbfs} dBFS`;
  const thresholdDbfs = Number(microphone.voice_threshold_dbfs);
  microphoneThreshold.textContent = Number.isFinite(thresholdDbfs) ? `${thresholdDbfs.toFixed(1)} dBFS` : "—";
  const levelDbfs = Number(microphone.level_dbfs);
  const tested = microphone.sampled && Number.isFinite(levelDbfs) && Number.isFinite(thresholdDbfs);
  microphoneWouldTrigger.textContent = tested ? (levelDbfs >= thresholdDbfs ? "YES" : "NO") : "NOT TESTED";
  microphoneWouldTrigger.classList.toggle("trigger-yes", tested && levelDbfs >= thresholdDbfs);
  microphoneWouldTrigger.classList.toggle("trigger-no", tested && levelDbfs < thresholdDbfs);
  const dbMeterPercent = Number.isFinite(levelDbfs) ? Math.max(0, Math.min(100, ((levelDbfs + 60) / 60) * 100)) : 0;
  const thresholdPercent = Number.isFinite(thresholdDbfs) ? Math.max(0, Math.min(100, ((thresholdDbfs + 60) / 60) * 100)) : 0;
  microphoneMeter.style.width = `${dbMeterPercent}%`;
  microphoneThresholdMarker.style.left = `${thresholdPercent}%`;
  speechModelStatus.textContent = microphone.offline_transcription_available
    ? `Offline model ready: ${microphone.speech_model}`
    : `Offline model not installed: ${microphone.speech_model}`;
  transcribeMicrophone.disabled = !microphone.offline_transcription_available;
  if (microphone.transcript !== null && microphone.transcript !== undefined) {
    microphoneTranscript.textContent = microphone.transcript || "No speech recognized";
    transcriptionTime.textContent = microphone.transcription_seconds === null
      ? ""
      : `Processed locally in ${microphone.transcription_seconds} seconds`;
  }
}

async function refreshSensorStatus() {
  renderSensorStatus(await request("/api/sensors/status"));
}

async function pollManualCamera() {
  if (manualCameraPolling || currentOperationMode !== "manual" || !manualCameraEnabled.checked) return;
  manualCameraPolling = true;
  try {
    await fetch(`/api/sensors/camera/frame.jpg?t=${Date.now()}`, { cache: "no-store" });
    await refreshSensorStatus();
  } catch {
    // The persistent status indicator reports camera availability without interrupting operation.
  } finally {
    manualCameraPolling = false;
  }
}

function renderPerceptionStatus(body) {
  perceptionState.textContent = body.enabled ? "monitoring" : "stopped";
  perceptionState.classList.toggle("neutral", !body.enabled);
  headerAiStatus.textContent = body.enabled ? body.phase.replaceAll("_", " ") : "stopped";
  setStatusLight(
    statusLights.ai,
    body.phase === "sensor_error" ? "error" : body.enabled ? "ok" : "off",
  );
  perceptionPhase.textContent = body.phase.replaceAll("_", " ");
  const cueStates = {
    stopped: ["idle", "AI MODE STOPPED", "Start AI Mode when you are ready for visitors."],
    starting: ["detected", "STARTING AI MODE", "Preparing the camera and microphone."],
    scanning: ["idle", "WAITING FOR A VISITOR", "Skelly is watching for someone to approach."],
    confirming_presence: ["detected", "VISITOR DETECTED", "Hold still for just a moment."],
    visitor_confirmed: ["detected", "GET READY TO SPEAK", "Skelly has seen you."],
    welcoming: ["detected", "GREETING VISITOR", "Skelly is playing the saved welcome line."],
    waiting_to_listen: ["detected", "GET READY TO SPEAK", "The microphone will open momentarily."],
    listening: ["listening", "SPEAK NOW — I'M LISTENING", "Skelly's green eyes also mean the microphone is open."],
    thinking: ["thinking", "THINKING…", "Skelly's spiral eyes mean your answer is being prepared."],
    response_ready: ["detected", "READY FOR THE NEXT TURN", "Skelly will listen again while you remain nearby."],
    transcript_captured: ["detected", "I HEARD YOU", "Your words were captured."],
    no_speech: ["error", "I DIDN'T HEAR THAT", "Wait for green eyes, then speak clearly."],
    confirming_departure: ["idle", "WAITING FOR VISITOR", "The current visitor may have stepped away."],
    rearmed: ["idle", "READY FOR A NEW VISITOR", "Skelly is watching again."],
    paused_for_fpp: ["thinking", "FPP SONG PLAYING", "AI listening and lures will resume when the song stops."],
    paused_for_show: ["thinking", "SHOW MODE ACTIVE", "Visitor listening is paused until the show ends."],
    sensor_error: ["error", "SENSOR NEEDS ATTENTION", body.last_error || "Check the camera and microphone."],
  };
  const [cueClass, cueTitle, cueHelp] = cueStates[body.phase] || ["idle", body.phase.replaceAll("_", " ").toUpperCase(), "Skelly AI is running."];
  interactionCue.className = `interaction-cue ${cueClass}`;
  interactionCueTitle.textContent = cueTitle;
  interactionCueHelp.textContent = cueHelp;
  perceptionArmed.textContent = body.session_active ? "conversation active" : "waiting";
  perceptionConfirmation.textContent = body.session_active
    ? `${body.clear_streak} / ${body.clear_confirmations_required} clear`
    : `${body.presence_streak} / ${body.presence_confirmations_required} present`;
  perceptionEventCount.textContent = `${body.turn_count} / ${body.event_count}`;
  startPerception.disabled = body.enabled;
  stopPerception.disabled = !body.enabled;
  const triggerStates = body.trigger_states || {};
  [[triggerAudioDot, triggerStates.audio], [triggerFaceDot, triggerStates.face], [triggerMotionDot, triggerStates.motion]].forEach(([dot, active]) => {
    if (!dot) return;
    dot.classList.toggle("active", Boolean(active));
  });

  perceptionEvents.replaceChildren();
  if (!body.events.length) {
    const empty = document.createElement("li");
    empty.className = "muted";
    empty.textContent = "No visitor speech captured yet.";
    perceptionEvents.append(empty);
  } else {
    body.events.forEach((event) => {
      const item = document.createElement("li");
      const transcript = document.createElement("strong");
      transcript.textContent = `“${event.transcript}”`;
      const detail = document.createElement("div");
      const occurred = new Date(event.occurred_at).toLocaleTimeString();
      detail.textContent = `${occurred} · faces ${event.face_count} · people ${event.person_count} · ${event.voice_level_dbfs} dBFS`;
      detail.className = "muted";
      item.append(transcript, detail);
      if (event.ai_response) {
        const reply = document.createElement("div");
        reply.className = "ai-event-response";
        reply.textContent = `${currentOperationSettings?.skelly_name || "Skelly"}: ${event.ai_response}`;
        const actions = document.createElement("small");
        actions.className = "muted";
        const voice = event.speech_spoken ? "spoken through Skelly" : "text only";
        const timings = [
          `listen ${event.listening_seconds ?? "?"}s`,
          `STT finish ${event.transcription_seconds ?? "?"}s${event.transcription_mode === "streaming" ? " (live)" : ""}`,
          `AI ${event.ai_generation_seconds ?? "?"}s (${event.brain_provider ?? "unknown"})`,
          `personality ${event.personality || "classic"}`,
        ];
        if (event.voice_generation_seconds != null) {
          const voiceLabel = event.voice_provider === "elevenlabs" ? "first audio" : "voice";
          timings.push(`${voiceLabel} ${event.voice_generation_seconds}s (${event.voice_provider ?? "cloud"})`);
        }
        if (event.playback_seconds != null) {
          timings.push(`${event.voice_provider === "elevenlabs" ? "stream + play" : "playback"} ${event.playback_seconds}s`);
        } else if (event.speech_seconds != null) {
          timings.push(`speech ${event.speech_seconds}s`);
        }
        actions.textContent = `${event.eye_icon} eyes | ${event.movement.replaceAll("_", " ")} | ${voice} | ${timings.join(" | ")}`;
        item.append(reply, actions);
        if (event.snapshot_url) {
          const snapshotLink = document.createElement("a");
          snapshotLink.className = "interaction-snapshot-thumb";
          snapshotLink.href = `${event.snapshot_url}?t=${encodeURIComponent(event.event_id)}`;
          snapshotLink.target = "_blank";
          snapshotLink.rel = "noopener";
          snapshotLink.title = "Open interaction snapshot";
          const snapshotImage = document.createElement("img");
          snapshotImage.src = `${event.snapshot_url}?thumb=1&t=${encodeURIComponent(event.event_id)}`;
          snapshotImage.alt = `Interaction snapshot for: ${event.transcript}`;
          snapshotImage.loading = "lazy";
          snapshotLink.append(snapshotImage);
          item.classList.add("has-snapshot");
          item.append(snapshotLink);
        }
        if (event.brain_fallback_reason || event.voice_fallback_reason) {
          const fallback = document.createElement("div");
          fallback.className = "result";
          fallback.textContent = `Automatic local fallback: ${event.brain_fallback_reason || event.voice_fallback_reason}`;
          item.append(fallback);
        }
        if (event.speech_error) {
          const speechError = document.createElement("div");
          speechError.className = "result";
          speechError.textContent = `Speech playback failed: ${event.speech_error}`;
          item.append(speechError);
        }
      } else if (event.ai_error) {
        const error = document.createElement("div");
        error.className = "result";
        error.textContent = `Local response unavailable: ${event.ai_error}`;
        item.append(error);
      }
      perceptionEvents.append(item);
    });
  }
  if (body.last_error) perceptionResult.textContent = body.last_error;
}

async function refreshPerceptionStatus() {
  renderPerceptionStatus(await request("/api/perception/status"));
}

function perceptionPollingIntervalForMode(mode) {
  return mode === "ai" ? 400 : 5000;
}

function schedulePerceptionPolling(mode = currentOperationMode) {
  if (!window.USA?.polling?.start) return;

  const intervalMs = perceptionPollingIntervalForMode(mode);
  if (perceptionPollingIntervalMs === intervalMs) return;

  perceptionPollingIntervalMs = intervalMs;

  window.USA.polling.start(
    "perception",
    () => refreshPerceptionStatus().catch(() => {}),
    intervalMs,
    { immediate: false }
  );
}

function renderBrainStatus(body) {
  const voiceReady = Boolean(body.local_speech?.available || body.voice_provider !== "local");
  brainAvailability.textContent = voiceReady ? "operator voice ready" : "voice unavailable";
  brainAvailability.classList.toggle("neutral", !voiceReady);
  brainTestButton.disabled = !voiceReady || brainBusy;
  brainVoiceButton.disabled = brainBusy || !manualMicrophoneEnabled.checked;
  brainResetButton.disabled = brainBusy;
  if (!voiceReady) brainResult.textContent = "Choose a working voice in Voice Tuning.";
}

function renderQuotaBar(bar, label, remaining, percent, noun) {
  if (!bar || !label) return;
  bar.classList.remove("good", "warn", "low", "unknown");
  const fill = bar.querySelector(".quota-fill");
  if (!Number.isFinite(Number(remaining)) || !Number.isFinite(Number(percent))) {
    bar.classList.add("unknown");
    if (fill) fill.style.width = "0%";
    label.textContent = "Not available";
    bar.removeAttribute("aria-valuenow");
    return;
  }
  const pct = Math.max(0, Math.min(100, Number(percent)));
  bar.classList.add(pct > 50 ? "good" : pct >= 10 ? "warn" : "low");
  if (fill) fill.style.width = `${pct}%`;
  label.textContent = `${Number(remaining).toLocaleString()} ${noun} remaining`;
  bar.setAttribute("aria-valuemin", "0");
  bar.setAttribute("aria-valuemax", "100");
  bar.setAttribute("aria-valuenow", String(Math.round(pct)));
}

function renderOperateElevenLabsFuel(remaining, percent) {
  if (!operateElevenlabsFuel || !operateElevenlabsFuelValue) return;
  operateElevenlabsFuel.classList.remove("good", "warn", "low", "unknown");
  const fill = operateElevenlabsFuel.querySelector(".mini-fuel-fill");
  if (!Number.isFinite(Number(remaining)) || !Number.isFinite(Number(percent))) {
    operateElevenlabsFuel.classList.add("unknown");
    if (fill) fill.style.width = "0%";
    operateElevenlabsFuelValue.textContent = "—";
    operateElevenlabsFuel.title = "ElevenLabs credits unavailable";
    return;
  }
  const pct = Math.max(0, Math.min(100, Number(percent)));
  operateElevenlabsFuel.classList.add(pct > 50 ? "good" : pct >= 10 ? "warn" : "low");
  if (fill) fill.style.width = `${pct}%`;
  const amount = Number(remaining);
  operateElevenlabsFuelValue.textContent = amount >= 1000 ? `${(amount / 1000).toFixed(amount >= 100000 ? 0 : 1)}k` : amount.toLocaleString();
  operateElevenlabsFuel.title = `${amount.toLocaleString()} ElevenLabs credits remaining`;
}

async function refreshElevenLabsAccount() {
  if (!elevenlabsVoiceSelect) return;
  const previous = elevenlabsVoiceId.value.trim();
  try {
    const body = await request("/api/providers/elevenlabs/account");
    const voices = Array.isArray(body.voices) ? body.voices : [];
    const options = voices.map((voice) => new Option(voice.name || voice.voice_id, voice.voice_id));
    if (previous && !voices.some((voice) => voice.voice_id === previous)) {
      options.unshift(new Option(`Current / manual (${previous.slice(0, 8)}…)`, previous));
    }
    if (!options.length) options.push(new Option("No voices available", ""));
    elevenlabsVoiceSelect.replaceChildren(...options);
    elevenlabsVoiceSelect.value = previous || options[0].value;
    if (!previous && elevenlabsVoiceSelect.value) elevenlabsVoiceId.value = elevenlabsVoiceSelect.value;
    renderQuotaBar(elevenlabsCreditBar, elevenlabsCreditLabel, body.remaining, body.remaining_percent, "credits");
    renderOperateElevenLabsFuel(body.remaining, body.remaining_percent);
    if (body.cached && body.error) providerResult.textContent = `Using cached ElevenLabs voices: ${body.error}`;
  } catch (error) {
    renderQuotaBar(elevenlabsCreditBar, elevenlabsCreditLabel, null, null, "credits");
    renderOperateElevenLabsFuel(null, null);
  }
}


function providerPayload() {
  return {
    brain_provider: brainProvider.value,
    voice_provider: voiceProvider.value,
    local_voice: localVoice.value,
    local_speed: Number(localSpeed.value),
    local_pitch: Number(localPitch.value),
    local_word_gap: Number(localGap.value),
    groq_voice: groqVoice.value,
    groq_voice_style: groqVoiceStyle.value,
    elevenlabs_voice_id: elevenlabsVoiceId.value.trim(),
    elevenlabs_model: elevenlabsModel.value,
    elevenlabs_speed: Number(elevenlabsSpeed.value),
    elevenlabs_volume_percent: Number(elevenlabsVolume.value),
    speaker_preroll_ms: Number(speakerPreroll.value),
    jaw_activity_percent: Number(jawActivity.value),
  };
}

function updateProviderHelp() {
  renderVoiceProviderControls();
  brainProviderHelp.textContent = brainProvider.value === "groq"
    ? "Fast cloud responses using the owner's Groq quota."
    : "Private and offline, but slower on a Raspberry Pi 4.";
  voiceProviderHelp.textContent = voiceProvider.value === "groq"
    ? "Natural Orpheus speech using the owner’s Groq account limits."
    : voiceProvider.value === "elevenlabs"
      ? `${elevenlabsModel.value === "eleven_v3" ? "Preview-quality v3" : "Lower-latency"} speech; character credits may be used.`
      : "No cloud usage. Character voice remains intentionally synthetic.";
  providerState.textContent = `${brainProvider.value} brain + ${voiceProvider.value} voice`;
  providerState.classList.toggle(
    "neutral",
    brainProvider.value === "local" && voiceProvider.value === "local",
  );
  renderProviderPresetState();
}

function selectedProviderPreset() {
  if (brainProvider.value === "local" && voiceProvider.value === "local") return "offline";
  if (brainProvider.value === "groq" && voiceProvider.value === "groq") return "cloud";
  if (brainProvider.value === "groq" && voiceProvider.value === "elevenlabs") return "best";
  return "custom";
}

function renderProviderPresetState() {
  const selected = selectedProviderPreset();
  document.querySelectorAll("[data-provider-preset]").forEach((button) => {
    const active = button.dataset.providerPreset === selected;
    button.classList.toggle("selected", active);
    button.classList.toggle("secondary", !active);
    button.setAttribute("aria-pressed", String(active));
  });
  providerCustomPreset.hidden = selected !== "custom";
  providerCustomPreset.classList.toggle("selected", selected === "custom");
  providerCustomPreset.classList.toggle("secondary", selected !== "custom");
  providerCustomPreset.setAttribute("aria-pressed", String(selected === "custom"));
}

function renderProviderStatus(body) {
  localVoice.replaceChildren(...body.local_voices.map((name) => new Option(name, name)));
  groqVoice.replaceChildren(...body.groq_voices.map((name) => new Option(name, name)));
  const settings = body.settings;
  brainProvider.value = settings.brain_provider;
  voiceProvider.value = settings.voice_provider;
  localVoice.value = settings.local_voice;
  localSpeed.value = settings.local_speed;
  localPitch.value = settings.local_pitch;
  localGap.value = settings.local_word_gap;
  groqVoice.value = settings.groq_voice;
  groqVoiceStyle.value = settings.groq_voice_style;
  elevenlabsVoiceId.value = settings.elevenlabs_voice_id;
  elevenlabsModel.value = settings.elevenlabs_model;
  elevenlabsSpeed.value = settings.elevenlabs_speed;
  elevenlabsVolume.value = settings.elevenlabs_volume_percent;
  speakerPreroll.value = settings.speaker_preroll_ms;
  jawActivity.value = settings.jaw_activity_percent;
  document.querySelector("#local-speed-value").textContent = localSpeed.value;
  document.querySelector("#local-pitch-value").textContent = localPitch.value;
  document.querySelector("#local-gap-value").textContent = localGap.value;
  document.querySelector("#elevenlabs-speed-value").textContent = `${Number(elevenlabsSpeed.value).toFixed(2)}×`;
  document.querySelector("#elevenlabs-volume-value").textContent = `${elevenlabsVolume.value}%`;
  document.querySelector("#speaker-preroll-value").textContent = `${speakerPreroll.value} ms`;
  renderJawActivity();
  groqKeyStatus.textContent = body.groq.key_configured ? "key saved" : "not saved";
  elevenlabsKeyStatus.textContent = body.elevenlabs.key_configured ? "key saved" : "not saved";
  if (groqKeyDetails && body.groq.key_configured && !groqKeyDetails.dataset.userOpened) groqKeyDetails.open = false;
  if (elevenlabsKeyDetails && body.elevenlabs.key_configured && !elevenlabsKeyDetails.dataset.userOpened) elevenlabsKeyDetails.open = false;
  providerWarning.textContent = body.cloud_usage_warning;
  updateProviderHelp();
  if (body.elevenlabs.key_configured) refreshElevenLabsAccount();
}

[groqKeyDetails, elevenlabsKeyDetails].filter(Boolean).forEach((details) => {
  details.addEventListener("toggle", () => { if (details.open) details.dataset.userOpened = "true"; });
});

async function refreshProviderStatus() {
  renderProviderStatus(await request("/api/providers/status"));
}

async function refreshBrainStatus() {
  renderBrainStatus(await request("/api/brain/status"));
}

function renderManualResult(body) {
  const speech = body.speech || {};

  brainResult.textContent = speech.spoken
    ? `Sent through Skelly: "${body.spoken_response}"`
    : `Response ready, but audio could not play: ${speech.error || "speaker unavailable"}`;
}

function renderAudioOutputControls(settings = currentOperationSettings || {}) {
  if (!audioOutputSelect) return;
  const selected = audioOutputSelect.value || settings.audio_output || "skelly";
  if (externalBluetoothControls) externalBluetoothControls.hidden = selected !== "external_bluetooth";
  if (audioOutputNote) {
    if (selected === "skelly") {
      audioOutputNote.textContent = "Uses the existing Skelly speaker pairing and auto-connect path.";
    } else if (selected === "external_bluetooth") {
      audioOutputNote.textContent = jawFollowSpeech?.checked !== false
        ? "Speech plays through the external speaker while Skelly remains connected for jaw-follow audio."
        : "Speech plays only through the selected external Bluetooth speaker.";
    } else {
      audioOutputNote.textContent = jawFollowSpeech?.checked !== false
        ? "Speech uses the Pi's current system output while Skelly remains connected for jaw-follow audio."
        : "Speech uses the Pi's current system/USB audio output.";
    }
  }
}

function operationSettingsPayload() {
  return {
    skelly_name: skellyName.value.trim() || "Skelly",
    personality: selectedPersonalityPool()[0] || "classic",
    personality_pool: selectedPersonalityPool(),
    custom_personality: customPersonality?.value.trim() || "",
    hardware_profile: hardwareProfile.value,
    default_mode: defaultOperationMode.value,
    auto_start: autoStartOperation.checked && defaultOperationMode.value !== "idle",
    device_configured: currentOperationSettings?.device_configured !== false,
    control_address: currentOperationSettings?.control_address ?? null,
    speaker_address: currentOperationSettings?.speaker_address ?? null,
    audio_output: audioOutputSelect?.value || currentOperationSettings?.audio_output || "skelly",
    external_bluetooth_address: currentOperationSettings?.external_bluetooth_address ?? null,
    external_bluetooth_name: currentOperationSettings?.external_bluetooth_name ?? null,
    jaw_follow_speech: jawFollowSpeech?.checked !== false,
    jaw_sync_offset_ms: Number(jawSyncOffset?.value ?? -750),
    jaw_mirror_level_percent: Number(jawMirrorLevel?.value ?? currentOperationSettings?.jaw_mirror_level_percent ?? 100),
    mute_skelly_speaker_on_external: muteSkellySpeakerOnExternal?.checked !== false,
    skelly_speaker_restore_volume: currentOperationSettings?.skelly_speaker_restore_volume ?? 100,
    allow_fpp_override: hardwareProfile.value === "dac" && allowFppOverride.checked,
    manual_camera_enabled: manualCameraEnabled.checked,
    manual_microphone_enabled: manualMicrophoneEnabled.checked,
    listening_sensitivity: Number(listeningSensitivity.value),
    trigger_on_audio: triggerOnAudio.checked,
    trigger_on_face: triggerOnFace.checked,
    trigger_on_motion: triggerOnMotion.checked,
    camera_mount: cameraMountChoices.find((input) => input.checked)?.value || "stationary",
    welcome_enabled: currentOperationSettings?.welcome_enabled ?? false,
    welcome_message: currentOperationSettings?.welcome_message ?? "",
    nag_mode: nagMode.value,
    nag_delay_seconds: Number(nagDelay.value),
    nag_cooldown_seconds: Number(nagCooldown.value),
    nag_max_per_visitor: Number(nagMax.value),
    nag_require_presence: nagRequirePresence.checked,
    nag_unattended_enabled: nagUnattendedEnabled.checked,
    nag_unattended_interval_seconds: Number(nagUnattendedInterval.value),
  };
}

async function saveOperationSettings() {
  return request("/api/operation/settings", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(operationSettingsPayload()),
  });
}

function formatLureInterval(value) {
  const seconds = Number(value);
  if (seconds % 60 === 0) return `${seconds / 60}m`;
  return `${Math.floor(seconds / 60)}m ${seconds % 60}s`;
}

[
  [nagDelay, nagDelayValue, (value) => `${value}s`],
  [nagCooldown, nagCooldownValue, (value) => `${value}s`],
  [nagMax, nagMaxValue, (value) => value],
  [nagUnattendedInterval, nagUnattendedIntervalValue, formatLureInterval],
].forEach(([input, output, format]) => {
  input.addEventListener("input", () => { output.textContent = format(input.value); });
});

[triggerOnAudio, triggerOnFace, triggerOnMotion, ...cameraMountChoices].forEach((input) => {
  input.addEventListener("change", async () => {
    if (![triggerOnAudio, triggerOnFace, triggerOnMotion].some((item) => item.checked)) {
      input.checked = true;
      triggerSourceResult.textContent = "At least one trigger source must stay enabled.";
      return;
    }
    triggerSourceResult.textContent = "Saving…";
    try {
      await saveOperationSettings();
      triggerSourceResult.textContent = "Saved";
      window.setTimeout(() => { triggerSourceResult.textContent = ""; }, 1500);
    } catch (error) {
      triggerSourceResult.textContent = error.message;
    }
  });
});


saveVisitorEngagement.addEventListener("click", async () => {
  saveVisitorEngagement.disabled = true;
  visitorEngagementResult.textContent = "Saving visitor behavior...";
  try {
    await saveOperationSettings();
    await refreshStatus();
    visitorEngagementResult.textContent = "Visitor behavior saved.";
  } catch (error) {
    visitorEngagementResult.textContent = error.message;
  } finally {
    saveVisitorEngagement.disabled = false;
  }
});


function selectedPersonalityPool() {
  const selected = personalityPills
    .filter((pill) => pill.classList.contains("selected"))
    .map((pill) => pill.dataset.personality);
  return selected.length ? selected : ["classic"];
}

personalityPills.forEach((pill) => {
  pill.addEventListener("click", () => {
    personalityDirty = true;
    pill.classList.toggle("selected");
    pill.setAttribute("aria-pressed", pill.classList.contains("selected") ? "true" : "false");
    let selected = selectedPersonalityPool();
    if (!personalityPills.some((item) => item.classList.contains("selected"))) {
      const classic = personalityPills.find((item) => item.dataset.personality === "classic");
      if (classic) {
        classic.classList.add("selected");
        classic.setAttribute("aria-pressed", "true");
      }
      selected = ["classic"];
    }
    if (customPersonalitySetting) customPersonalitySetting.hidden = !selected.includes("custom");
    if (personalityResult) {
      personalityResult.textContent = selected.length > 1
        ? `${selected.length} personalities selected — one will be chosen per AI response.`
        : `${selected[0][0].toUpperCase()}${selected[0].slice(1)} selected.`;
    }
  });
});

if (customPersonality) {
  customPersonality.addEventListener("input", () => {
    personalityDirty = true;
  });
}

if (savePersonality) {
  savePersonality.addEventListener("click", async () => {
    savePersonality.disabled = true;
    personalityResult.textContent = "Saving personality mix...";
    try {
      const selected = selectedPersonalityPool();
      await saveOperationSettings();
      personalityDirty = false;
      await refreshStatus();
      personalityResult.textContent = selected.length > 1
        ? `${selected.length}-personality mix saved. USA will choose one per AI response.`
        : `${selected[0][0].toUpperCase()}${selected[0].slice(1)} personality saved.`;
    } catch (error) {
      personalityResult.textContent = error.message;
    } finally {
      savePersonality.disabled = false;
    }
  });
}

operationSettingsForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const submit = event.submitter;
  if (submit) submit.disabled = true;
  operationSettingsResult.textContent = "Saving this Pi's operating preferences...";
  try {
    await saveOperationSettings();
    await refreshStatus();
    operationSettingsResult.textContent = "Preferences saved on this Pi.";
  } catch (error) {
    operationSettingsResult.textContent = error.message;
  } finally {
    if (submit) submit.disabled = false;
  }
});

defaultOperationMode.addEventListener("change", () => {
  const idle = defaultOperationMode.value === "idle";
  if (idle) autoStartOperation.checked = false;
  autoStartOperation.disabled = idle;
  startDefaultOperation.textContent = idle
    ? "Remain idle"
    : `Start ${operationModeName(defaultOperationMode.value)}`;
});

hardwareProfile.addEventListener("change", () => {
  renderFppOverrideAvailability(hardwareProfile.value);
});


listeningSensitivity.addEventListener("input", () => {
  listeningSensitivityValue.textContent = listeningSensitivity.value;
});

listeningSensitivity.addEventListener("change", async () => {
  listeningSensitivityValue.textContent = listeningSensitivity.value;
  microphoneResult.textContent = "Saving listening sensitivity…";
  try {
    await saveOperationSettings();
    await refreshSensorStatus();
    microphoneResult.textContent = `Listening sensitivity saved at ${listeningSensitivity.value}. Record a one-second sample to verify normal speech crosses the trigger.`;
  } catch (error) {
    microphoneResult.textContent = error.message;
  }
});

[manualCameraEnabled, manualMicrophoneEnabled].forEach((control) => {
  control.addEventListener("change", async () => {
    brainVoiceButton.disabled = !manualMicrophoneEnabled.checked;
    try {
      await saveOperationSettings();
      brainResult.textContent = `${control === manualCameraEnabled ? "Camera" : "Microphone"} ${control.checked ? "enabled" : "disabled"}.`;
    } catch (error) {
      brainResult.textContent = error.message;
    }
  });
});

async function startSelectedOperation(selectedMode, button, resultElement = operationResult) {
  const modeName = operationModeName(selectedMode);
  resultElement.textContent = selectedMode === "idle"
    ? "Releasing interaction and motor outputs..."
    : `Preparing ${modeName}...`;
  button.disabled = true;
  document.querySelectorAll("[data-start-operation]").forEach((item) => { item.disabled = true; });
  try {
    const body = selectedMode === "idle"
      ? await request("/api/operation/stop", { method: "POST" })
      : await request("/api/operation/start", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ mode: selectedMode }),
        });
    renderStatus(body);
    resultElement.textContent = selectedMode === "idle"
      ? "Skelly is safely in standby."
      : `${modeName} is ready.`;
    if (selectedMode === "classic") { selectDashboardTab("operate"); selectMediaSource("pi"); }
    if (selectedMode === "ai") await refreshPerceptionStatus();
  } catch (error) {
    resultElement.textContent = error.message;
    await refreshStatus();
    if (operationReady.textContent !== "update required") button.disabled = false;
  }
}

document.querySelectorAll("[data-start-operation]").forEach((button) => {
  button.addEventListener("click", async () => {
    await startSelectedOperation(button.dataset.startOperation, button);
  });
});

startDefaultOperation.addEventListener("click", async () => {
  await startSelectedOperation(
    currentOperationSettings?.default_mode || "ai",
    startDefaultOperation,
    setupStartResult,
  );
});

forgetSkelly.addEventListener("click", () => {
  forgetSkellyResult.textContent = "";
  forgetSkellyDialog.showModal();
});

confirmForgetSkelly.addEventListener("click", async () => {
  confirmForgetSkelly.disabled = true;
  forgetSkellyResult.textContent = "Releasing Skelly and removing the saved speaker pairing...";
  try {
    const body = await request("/api/setup/forget-skelly", { method: "POST" });
    renderStatus(body);
    forgetSkellyDialog.close();
    setupStartResult.textContent = body.warnings?.length
      ? `Skelly was released. ${body.warnings.join(" ")}`
      : "Skelly was released and forgotten by this Pi. Its onboard media was not changed.";
  } catch (error) {
    forgetSkellyResult.textContent = error.message;
  } finally {
    confirmForgetSkelly.disabled = false;
  }
});

stopOperation.addEventListener("click", async () => {
  stopOperation.disabled = true;
  operationResult.textContent = "Stopping interaction and releasing motor outputs...";
  try {
    renderStatus(await request("/api/operation/stop", { method: "POST" }));
    operationResult.textContent = "Skelly is safely in standby.";
  } catch (error) {
    operationResult.textContent = error.message;
  }
});

function renderMediaStatus(body) {
  currentMediaStatus = body;
  speakerVolume.value = String(Math.max(0, Math.min(100, Number(body.volume ?? 100))));
  speakerVolumeValue.textContent = `${Math.round(Number(speakerVolume.value))}%`;
  renderSpeakerMuteState();
  mediaLibrary.replaceChildren();
  const filter = mediaFilter.value.trim().toLowerCase();
  const files = (body.files || []).filter((file) => !filter || String`${file.display_name || ""} ${file.name || ""}`.toLowerCase().includes(filter));
  if (!files.length) {
    const empty = document.createElement("p");
    empty.className = "muted";
    empty.textContent = filter ? "No stored files match that filter." : body.available
      ? "No media files reported yet. Press Refresh media list."
      : "Connect the prop and start The Lab first.";
    mediaLibrary.append(empty);
    return;
  }
  const table = document.createElement("table");
  table.className = "media-table";
  const head = document.createElement("thead");
  head.innerHTML = "<tr><th>On</th><th>Name</th><th>Head light</th><th>Torso light</th><th>Movement</th><th>Eye</th><th>Actions</th></tr>";
  const bodyRows = document.createElement("tbody");
  files.forEach((file) => {
    const row = document.createElement("tr");
    const enabledCell = document.createElement("td");
    const enabled = document.createElement("input");
    enabled.type = "checkbox";
    enabled.checked = file.enabled !== false;
    enabled.addEventListener("change", async () => {
      enabled.disabled = true;
      try {
        renderMediaStatus(await request("/api/media/enabled", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ serial: Number(file.serial), enabled: enabled.checked }) }));
      } catch (error) {
        enabled.checked = !enabled.checked;
        enabled.disabled = false;
        mediaResult.textContent = error.message;
      }
    });
    enabledCell.append(enabled);
    const nameCell = document.createElement("td");
    const title = document.createElement("strong");
    title.textContent = file.name || `Media file ${file.serial}`;
    const meta = document.createElement("small");
    meta.className = "muted";
    const isFactoryMedia = Number(file.serial) >= 1 && Number(file.serial) <= 6;
    meta.textContent = `#${file.serial}${file.order ? ` · order ${file.order}` : ""}${isFactoryMedia ? " · factory · protected" : ""}`;
    nameCell.append(title, meta);
    const lightCell = (light) => {
      const cell = document.createElement("td");
      const dot = document.createElement("span");
      dot.className = "color-dot";
      dot.style.background = light ? `rgb(${light.r}, ${light.g}, ${light.b})` : "#334155";
      dot.title = light ? `Brightness ${light.brightness}` : "No light data";
      cell.append(dot);
      return cell;
    };
    const movement = document.createElement("td");
    const movementNames = { 0: "None", 1: "Head", 2: "Arm", 3: "Head + arm", 4: "Torso", 5: "Head + torso", 6: "Torso + arm", 7: "Head + arm + torso", 255: "All" };
    movement.textContent = movementNames[file.action] || `Action ${file.action}`;
    const eye = document.createElement("td");
    const eyeImage = document.createElement("img");
    eyeImage.className = "media-eye";
    eyeImage.src = `/static/eye_icon_${file.eye || 1}.png`;
    eyeImage.alt = `Eye ${file.eye || 1}`;
    eye.append(eyeImage, document.createTextNode(String(file.eye || 1)));
    const actions = document.createElement("td");
    actions.className = "media-actions";
    const play = document.createElement("button");
    play.type = "button";
    play.className = "secondary";
    const playing = Number(body.playing_serial) === Number(file.serial);
    play.textContent = playing ? "■ Stop" : "▶ Play";
    play.addEventListener("click", async () => {
      play.disabled = true;
      mediaResult.textContent = playing ? `Stopping ${title.textContent}...` : `Playing ${title.textContent}...`;
      try {
        renderMediaStatus(await request("/api/media/play", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ serial: Number(file.serial), enabled: !playing }),
        }));
        mediaResult.textContent = playing ? "Playback stopped." : `${title.textContent} is playing on Skelly.`;
      } catch (error) {
        mediaResult.textContent = error.message;
        play.disabled = false;
      }
    });
    const edit = document.createElement("button");
    edit.type = "button";
    edit.className = "secondary";
    edit.textContent = "Edit";
    edit.addEventListener("click", () => openMediaEditor(file));
    actions.append(play, edit);
    if (!isFactoryMedia) {
      const remove = document.createElement("button");
      remove.type = "button";
      remove.className = "warning";
      remove.textContent = "Delete";
      remove.addEventListener("click", async () => {
        const displayName = title.textContent || `media file #${file.serial}`;
        if (!window.confirm(`Delete ${displayName} from Skelly? This cannot be undone.`)) return;
        remove.disabled = true;
        mediaResult.textContent = `Deleting ${displayName} from Skelly...`;
        try {
          const updated = await request("/api/media/delete", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ serial: Number(file.serial) }),
          });
          renderMediaStatus(updated);
          mediaResult.textContent = `${displayName} was deleted from Skelly.`;
        } catch (error) {
          mediaResult.textContent = error.message;
          remove.disabled = false;
        }
      });
      actions.append(remove);
    }
    row.append(enabledCell, nameCell, lightCell(file.lights?.[1]), lightCell(file.lights?.[0]), movement, eye, actions);
    bodyRows.append(row);
  });
  table.append(head, bodyRows);
  mediaLibrary.append(table);
}

async function refreshMediaStatus() {
  const body = await request("/api/media/status");
  renderMediaStatus(body);
  return body;
}

async function refreshMediaFromSkelly() {
  refreshMedia.disabled = true;
  mediaResult.textContent = "Reading the media list from Skelly...";
  try {
    const body = await request("/api/media/refresh", { method: "POST" });
    renderMediaStatus(body);
    mediaResult.textContent = `${body.file_count} media file${body.file_count === 1 ? "" : "s"} found.`;
    return body;
  } finally {
    refreshMedia.disabled = false;
  }
}

refreshMedia.addEventListener("click", async () => {
  try {
    await refreshMediaFromSkelly();
  } catch (error) {
    mediaResult.textContent = error.message;
  }
});

mediaFilter.addEventListener("input", () => {
  if (currentMediaStatus) renderMediaStatus(currentMediaStatus);
});

function mediaUploadPhaseText(phase) {
  return {
    checking_capacity: "Checking Skelly…",
    starting: "Starting Bluetooth transfer…",
    transferring: "Sending audio to Skelly…",
    finishing: "Finishing and saving on Skelly…",
    complete: "Upload complete.",
    failed: "Upload failed.",
  }[phase] || "Preparing transfer…";
}

function renderMediaUploadProgress(progress, fallbackName = "") {
  const value = Math.max(0, Math.min(100, Number(progress?.percent ?? 0)));
  mediaUploadProgress.hidden = false;
  mediaUploadProgressName.textContent = progress?.name || fallbackName || "Uploading audio";
  mediaUploadProgressPercent.textContent = `${Math.round(value)}%`;
  mediaUploadProgressBar.value = value;
  mediaUploadProgressBar.textContent = `${Math.round(value)}%`;
  mediaUploadProgressPhase.textContent = mediaUploadPhaseText(progress?.phase);
}

async function pollMediaUploadProgress(fallbackName) {
  try {
    const body = await request("/api/media/status");
    renderMediaUploadProgress(body.upload_progress || {}, fallbackName);
  } catch (_error) {
    // The upload request remains authoritative; a missed progress poll is harmless.
  }
}

function startMediaUploadProgress(name) {
  if (mediaUploadPollTimer) clearInterval(mediaUploadPollTimer);
  renderMediaUploadProgress({ name, percent: 0, phase: "starting" }, name);
  mediaUploadPollTimer = setInterval(() => pollMediaUploadProgress(name), 250);
}

function finishMediaUploadProgress(success, name) {
  if (mediaUploadPollTimer) {
    clearInterval(mediaUploadPollTimer);
    mediaUploadPollTimer = null;
  }
  renderMediaUploadProgress(
    { name, percent: success ? 100 : Number(mediaUploadProgressBar.value || 0), phase: success ? "complete" : "failed" },
    name,
  );
  setTimeout(() => { mediaUploadProgress.hidden = true; }, success ? 1200 : 2500);
}

addMedia.addEventListener("click", () => mediaFileInput.click());
mediaFileInput.addEventListener("change", async () => {
  const file = mediaFileInput.files?.[0];
  if (!file) return;
  let succeeded = false;
  addMedia.disabled = true;
  mediaResult.textContent = `Uploading ${file.name} over Bluetooth. Keep Skelly powered on...`;
  startMediaUploadProgress(file.name);
  try {
    const response = await fetch(`/api/media/upload?filename=${encodeURIComponent(file.name)}`, {
      method: "POST",
      headers: { "Content-Type": "audio/mpeg" },
      body: file,
    });
    const body = await response.json();
    if (!response.ok) throw new Error(body.detail || `Upload failed (${response.status})`);
    succeeded = true;
    renderMediaStatus(body);
    mediaResult.textContent = `${file.name} was saved on Skelly.`;
  } catch (error) {
    mediaResult.textContent = error.message;
  } finally {
    finishMediaUploadProgress(succeeded, file.name);
    addMedia.disabled = false;
    mediaFileInput.value = "";
  }
});


function formatBytes(value) {
  const bytes = Math.max(0, Number(value || 0));
  if (bytes >= 1024 ** 3) return `${(bytes / 1024 ** 3).toFixed(bytes >= 10 * 1024 ** 3 ? 0 : 1)} GB`;
  if (bytes >= 1024 ** 2) return `${(bytes / 1024 ** 2).toFixed(1)} MB`;
  if (bytes >= 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${Math.round(bytes)} B`;
}

let generatedFseqExpanded = false;
function renderPiMediaStatus(body) {
  currentPiMediaStatus = body;
  piMediaLibrary.replaceChildren();
  const quota = Number(body.quota_bytes || 3 * 1024 ** 3);
  const usage = Number(body.usage_bytes || 0);
  piMediaUsage.textContent = `${formatBytes(usage)} used of ${formatBytes(quota)}`;
  piStorageFree.textContent = `${formatBytes(body.filesystem_free_bytes)} Pi storage free · 10 GB safety reserve`;
  piMediaQuotaGb.value = String(Math.max(1, Math.round(quota / 1024 ** 3)));
  const filter = piMediaFilter.value.trim().toLowerCase();
  const files = (body.files || []).filter((file) => !filter || `${file.name || ""} ${file.display_name || ""}`.toLowerCase().includes(filter));
  if (!files.length) {
    const empty = document.createElement("p");
    empty.className = "muted";
    empty.textContent = filter ? "No Pi Media files match that filter." : "No Pi Media files yet. Add an audio file.";
    piMediaLibrary.append(empty);
    return;
  }
  const table = document.createElement("table");
  table.className = "media-table pi-media-table";
  const head = document.createElement("thead");
  head.innerHTML = "<tr><th>Lure</th><th>Name</th><th>Head light</th><th>Torso light</th><th>Movement</th><th>Eye</th><th>Jaw</th><th>Actions</th></tr>";
  const rows = document.createElement("tbody");
  const generatedRows = document.createElement("tbody");
  const movementNames = { 0: "None", 1: "Head", 2: "Arm", 3: "Head + arm", 4: "Torso", 5: "Head + torso", 6: "Torso + arm", 7: "All", 255: "All" };
  files.forEach((file) => {
    const generated = file.generated_fseq === true || /^fseq-[a-f0-9]{32}\.wav$/i.test(file.name);
    const row = document.createElement("tr");
    const nameCell = document.createElement("td");
    const title = document.createElement("strong");
    title.textContent = file.display_name || file.name;
    const meta = document.createElement("small");
    meta.className = "muted";
    if (generated) {
      meta.textContent = `${formatBytes(file.size)} · Jaw movement track`;
    } else {
      meta.textContent = `${formatBytes(file.size)} · ${file.movement_activity || "normal"} movement${file.nag_response ? " · lure" : ""}`;
    }
    nameCell.append(title, meta);
    const lightCell = (light) => {
      const cell = document.createElement("td");
      const dot = document.createElement("span");
      dot.className = "color-dot";
      dot.style.background = light ? `rgb(${light.r}, ${light.g}, ${light.b})` : "#334155";
      cell.append(dot);
      return cell;
    };
    const movement = document.createElement("td");
    movement.textContent = movementNames[Number(file.action)] || `Action ${file.action}`;
    const eye = document.createElement("td");
    const eyeImage = document.createElement("img");
    eyeImage.className = "media-eye";
    eyeImage.src = `/static/eye_icon_${file.eye || 1}.png`;
    eyeImage.alt = `Eye ${file.eye || 1}`;
    eye.append(eyeImage, document.createTextNode(String(file.eye || 1)));
    const jaw = document.createElement("td");
    jaw.textContent = file.jaw_sync === false ? "Off" : "On";
    const lureCell = document.createElement("td");
    const lure = document.createElement("input");
    lure.type = "checkbox";
    lure.checked = file.nag_response === true;
    lure.setAttribute("aria-label", `Use ${file.name} as lure response`);

    lure.addEventListener("change", async () => {
      lure.disabled = true;
      try {
        renderPiMediaStatus(await request("/api/pi-media/edit", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            ...file,
            nag_response: lure.checked,
            head_light: file.lights?.[1],
            torso_light: file.lights?.[0],
          }),
        }));
        piMediaResult.textContent =
          `${file.name} ${lure.checked ? "enabled" : "disabled"} for lure playback.`;
      } catch (error) {
        lure.checked = !lure.checked;
        piMediaResult.textContent = error.message;
      } finally {
        lure.disabled = false;
      }
    });
    lureCell.append(lure);

    const actions = document.createElement("td");
    actions.className = "media-actions";
    const playing = String(body.playing_name || "") === String(file.name);
    const play = document.createElement("button");
    play.type = "button";
    play.className = "secondary";
    play.textContent = playing ? "■ Stop" : "▶ Play";
    play.addEventListener("click", async () => {
      play.disabled = true;
      try {
        renderPiMediaStatus(await request("/api/pi-media/play", {
          method: "POST", headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ name: file.name, enabled: !playing }),
        }));
        piMediaResult.textContent = playing ? "Pi Media playback stopped." : `${file.display_name || file.name} is playing from the Pi.`;
      } catch (error) {
        piMediaResult.textContent = error.message;
      } finally {
        play.disabled = false;
      }
    });
    const edit = document.createElement("button");
    edit.type = "button"; edit.className = "secondary"; edit.textContent = "Edit";
    edit.addEventListener("click", () => openMediaEditor(file, "pi"));
    const remove = document.createElement("button");
    remove.type = "button"; remove.className = "warning"; remove.textContent = "Delete";
    remove.addEventListener("click", async () => {
      if (!window.confirm(`Delete ${file.display_name || file.name} from Pi Media? This cannot be undone.`)) return;
      try {
        renderPiMediaStatus(await request("/api/pi-media/delete", {
          method: "POST", headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ name: file.name }),
        }));
        piMediaResult.textContent = `${file.display_name || file.name} was deleted from Pi Media.`;
      } catch (error) { piMediaResult.textContent = error.message; }
    });
    if (generated) {
      play.textContent = playing ? "■ Stop" : "Preview Jaw Movement";
      actions.append(play, edit, remove);
      row.append(nameCell, actions);
      generatedRows.append(row);
    } else {
      actions.append(play, edit, remove);
      row.append(lureCell, nameCell, lightCell(file.lights?.[1]), lightCell(file.lights?.[0]), movement, eye, jaw, actions);
      rows.append(row);
    }
  });
  if (rows.children.length) {
    table.append(head, rows);
    piMediaLibrary.append(table);
  } else {
    const empty=document.createElement("p");empty.className="muted";
    empty.textContent=filter?"No regular audio files match this filter.":"Your uploaded sounds and speech clips appear here.";
    piMediaLibrary.append(empty);
  }
  if (generatedRows.children.length) {
    generatedRows.append(...Array.from(generatedRows.children).sort((a, b) =>
      a.querySelector("strong").textContent.localeCompare(b.querySelector("strong").textContent,
        undefined, { sensitivity: "base", numeric: true })));
    const details=document.createElement("details");details.id="generated-fseq-media";details.className="operator-subsection";details.open=generatedFseqExpanded;
    const summary=document.createElement("summary");summary.textContent=`Generated FPP jaw tracks (${generatedRows.children.length})`;
    const help=document.createElement("p");help.className="muted";help.textContent="Timing audio created from FSEQ singing parts. FPP plays these automatically for linked songs; previews produce audible tones.";
    const generatedTable=document.createElement("table");generatedTable.className="media-table pi-media-table generated-fseq-table";
    const generatedHead=document.createElement("thead");generatedHead.innerHTML="<tr><th>Singing track</th><th>Actions</th></tr>";
    generatedTable.append(generatedHead,generatedRows);details.append(summary,help,generatedTable);
    details.addEventListener("toggle",()=>{generatedFseqExpanded=details.open;});piMediaLibrary.append(details);
  }
}

async function refreshPiMediaStatus() {
  const body = await request("/api/pi-media/status");
  renderPiMediaStatus(body);
  return body;
}

const MEDIA_SOURCE_STORAGE_KEY = "usa.classic.mediaSource";

function selectMediaSource(source, { persist = true } = {}) {
  const normalized = source === "pi" ? "pi" : "skelly";
  const pi = normalized === "pi";
  skellyMediaPanel.hidden = pi;
  piMediaPanel.hidden = !pi;
  showSkellyMedia.classList.toggle("selected", !pi);
  showPiMedia.classList.toggle("selected", pi);
  showSkellyMedia.setAttribute("aria-checked", String(!pi));
  showPiMedia.setAttribute("aria-checked", String(pi));
  if (persist) {
    try { window.localStorage.setItem(MEDIA_SOURCE_STORAGE_KEY, normalized); }
    catch (_error) { /* Persistence is optional; the selector still works. */ }
  }
  if (pi) refreshPiMediaStatus().catch((error) => { piMediaResult.textContent = error.message; });
}

function restoreMediaSource() {
  let source = "pi";
  try {
    const saved = window.localStorage.getItem(MEDIA_SOURCE_STORAGE_KEY);
    if (saved === "pi" || saved === "skelly") source = saved;
  } catch (_error) {
    // Browser storage can be unavailable in private/locked-down modes.
  }
  selectMediaSource(source, { persist: false });
}

const lurePiMediaDialog = document.querySelector("#lure-pi-media-dialog");
const libraryHome = document.createComment("Pi Media library home");
classicLibrarySection.before(libraryHome);
let lurePreviousSource = "skelly";
document.querySelector("#open-lure-pi-media").addEventListener("click", () => {
  lurePreviousSource = showPiMedia.getAttribute("aria-checked") === "true" ? "pi" : "skelly";
  document.querySelector("#lure-pi-media-content").append(classicLibrarySection);
  classicLibrarySection.hidden = false;
  selectMediaSource("pi", { persist: false });
  lurePiMediaDialog.showModal();
});
document.querySelector("#close-lure-pi-media").addEventListener("click", () => lurePiMediaDialog.close());
lurePiMediaDialog.addEventListener("close", () => {
  libraryHome.after(classicLibrarySection);
  selectMediaSource(lurePreviousSource, { persist: false });
  updateModeVisibility(currentOperationMode, hardwareProfile.value);
  document.querySelector("#open-lure-pi-media").focus();
});

showSkellyMedia.addEventListener("click", () => selectMediaSource("skelly"));
showPiMedia.addEventListener("click", () => selectMediaSource("pi"));
restoreMediaSource();
refreshPiMedia.addEventListener("click", async () => {
  try { await refreshPiMediaStatus(); piMediaResult.textContent = "Pi Media refreshed."; }
  catch (error) { piMediaResult.textContent = error.message; }
});
piMediaFilter.addEventListener("input", () => {
  if (currentPiMediaStatus) renderPiMediaStatus(currentPiMediaStatus);
});
const piUploadProgress = document.querySelector("#pi-media-upload-progress");
const piUploadName = document.querySelector("#pi-media-upload-name");
const piUploadPercent = document.querySelector("#pi-media-upload-percent");
const piUploadBar = document.querySelector("#pi-media-upload-bar");
const piUploadPhase = document.querySelector("#pi-media-upload-phase");
const piUploadCancel = document.querySelector("#pi-media-upload-cancel");

let activePiUpload = null;

function updatePiUploadProgress(percent, phase) {
  const value = Math.min(100, Math.max(0, Math.round(percent)));
  piUploadPercent.textContent = `${value}%`;
  piUploadBar.value = value;
  piUploadBar.textContent = `${value}%`;
  piUploadPhase.textContent = phase;
}

addPiMedia.addEventListener("click", () => {
  if (!activePiUpload) piMediaFileInput.click();
});

piUploadCancel.addEventListener("click", () => {
  if (activePiUpload) activePiUpload.abort();
});

piMediaFileInput.addEventListener("change", () => {
  const file = piMediaFileInput.files?.[0];
  if (!file || activePiUpload) return;

  const xhr = new XMLHttpRequest();
  activePiUpload = xhr;

  addPiMedia.disabled = true;
  piUploadProgress.hidden = false;
  piUploadName.textContent = file.name;
  piUploadCancel.disabled = false;
  piMediaResult.textContent = "";
  updatePiUploadProgress(0, "Preparing upload…");

  const finish = (message, phase, success = false) => {
    if (activePiUpload !== xhr) return;

    activePiUpload = null;
    addPiMedia.disabled = false;
    piMediaFileInput.value = "";
    piUploadCancel.disabled = true;
    piMediaResult.textContent = message;

    if (success) {
      updatePiUploadProgress(100, phase);
    } else {
      piUploadPhase.textContent = phase;
    }
  };

  xhr.upload.addEventListener("progress", (event) => {
    if (!event.lengthComputable) {
      piUploadPhase.textContent = "Uploading…";
      return;
    }

    const percent = (event.loaded / event.total) * 100;
    updatePiUploadProgress(
      percent,
      percent >= 100 ? "Processing on Pi…" : "Uploading to Pi…"
    );
  });

  xhr.upload.addEventListener("load", () => {
    if (activePiUpload === xhr) {
      updatePiUploadProgress(100, "Processing on Pi…");
    }
  });

  xhr.addEventListener("load", () => {
    let body = {};
    try {
      body = JSON.parse(xhr.responseText || "{}");
    } catch (_) {
      // nginx may return HTML for 413, 502, or 504 errors.
    }

    if (xhr.status >= 200 && xhr.status < 300) {
      renderPiMediaStatus(body);
      finish(`${file.name} was saved to Pi Media.`, "Upload complete.", true);
    } else {
      const detail = body.detail ||
        (xhr.status === 413 ? "File exceeds the upload limit." :
         xhr.status === 502 || xhr.status === 504 ?
         "Skelly did not respond. Check System Health." :
         `Upload failed (HTTP ${xhr.status}).`);

      finish(detail, "Upload failed.");
    }
  });

  xhr.addEventListener("error", () => {
    finish("Network error. Check your connection to Skelly.", "Upload failed.");
  });

  xhr.addEventListener("abort", () => {
    finish("Upload cancelled.", "Cancelled.");
  });

  xhr.addEventListener("timeout", () => {
    finish("Upload timed out. Try again.", "Timed out.");
  });

  xhr.open(
    "POST",
    `/api/pi-media/upload?filename=${encodeURIComponent(file.name)}`
  );
  xhr.timeout = 600000;
  xhr.setRequestHeader(
    "Content-Type",
    file.type || "application/octet-stream"
  );
  xhr.send(file);
});

savePiMediaQuota.addEventListener("click", async () => {
  savePiMediaQuota.disabled = true;
  try {
    renderPiMediaStatus(await request("/api/pi-media/quota", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ quota_gb: Number(piMediaQuotaGb.value) }),
    }));
    piMediaResult.textContent = "Pi Media limit updated.";
  } catch (error) { piMediaResult.textContent = error.message; }
  finally { savePiMediaQuota.disabled = false; }
});

function rgbToHex(light, fallback = "#ffffff") {
  if (!light) return fallback;
  return `#${[light.r, light.g, light.b].map((value) => Number(value || 0).toString(16).padStart(2, "0")).join("")}`;
}

function editLightValues(name) {
  const block = document.querySelector(`[data-edit-light="${name}"]`);
  const hex = block.querySelector(".edit-light-color").value.slice(1);
  return {
    brightness: Number(block.querySelector(".edit-light-brightness").value),
    r: parseInt(hex.slice(0, 2), 16),
    g: parseInt(hex.slice(2, 4), 16),
    b: parseInt(hex.slice(4, 6), 16),
    effect_mode: Number(block.querySelector(".edit-light-mode").value),
    cycle: block.querySelector(".edit-light-cycle").checked,
  };
}

function openMediaEditor(file, source = "skelly") {
  const isPi = source === "pi";
  document.querySelector("#media-edit-source").value = source;
  document.querySelector("#media-edit-name").value = file.name || "";
  document.querySelector("#pi-media-display-name-setting").hidden = !isPi;
  document.querySelector("#pi-media-display-name").value =
    file.display_name || file.name || "";
  document.querySelector("#media-editor-kicker").textContent = isPi ? "PI MEDIA PRESET" : "CLASSIC PRESET";
  const generated=isPi&&(file.generated_fseq===true||/^fseq-[a-f0-9]{32}\.wav$/i.test(file.name));
  document.querySelector("#media-edit-jaw-setting").hidden = !isPi||generated;
  document.querySelector("#media-edit-jaw-timing-setting").hidden = !generated;
  document.querySelector("#media-edit-jaw-timing").value = file.jaw_timing_offset_ms||0;
  document.querySelector("#media-edit-jaw-timing-value").textContent = `${file.jaw_timing_offset_ms||0} ms`;
  document.querySelector("#media-edit-jaw-sync").checked = file.jaw_sync !== false;
  document.querySelector("#media-movement-activity-setting").hidden = !isPi;
  document.querySelector("#media-movement-activity").value = file.movement_activity || "normal";
  document.querySelector("#save-media-preset").textContent = isPi ? "Save Pi Media preset" : "Save preset to Skelly";
  document.querySelector("#media-editor-title").textContent = isPi ? "Media preset" : file.name || `Media file ${file.serial}`;
  document.querySelector("#media-edit-serial").value = file.serial;
  const action = Number(file.action ?? 0);
  document.querySelector("#media-move-head").checked = Boolean(action & 1);
  document.querySelector("#media-move-arm").checked = Boolean(action & 2);
  document.querySelector("#media-move-torso").checked = Boolean(action & 4);
  document.querySelector("#media-move-all").checked = (action & 7) === 7 || action === 255;
  selectMediaEye(file.eye || 1);
  [["head", file.lights?.[1], "#00ff62"], ["torso", file.lights?.[0], "#3300ff"]].forEach(([name, light, fallback]) => {
    const block = document.querySelector(`[data-edit-light="${name}"]`);
    block.querySelector(".edit-light-color").value = rgbToHex(light, fallback);
    block.querySelector(".edit-light-brightness").value = String(light?.brightness ?? 200);
    block.querySelector(".edit-light-mode").value = String(light?.effect_mode ?? 1);
    block.querySelector(".edit-light-cycle").checked = Boolean(light?.cycle);
  });
  mediaEditorResult.textContent = "";
  mediaEditor.showModal();
}

const mediaMoveAll = document.querySelector("#media-move-all");
const mediaMoveParts = ["#media-move-head", "#media-move-arm", "#media-move-torso"].map((selector) => document.querySelector(selector));
mediaMoveAll.addEventListener("change", () => {
  mediaMoveParts.forEach((input) => { input.checked = mediaMoveAll.checked; });
});
mediaMoveParts.forEach((input) => {
  input.addEventListener("change", () => {
    mediaMoveAll.checked = mediaMoveParts.every((part) => part.checked);
  });
});

document.querySelector("#close-media-editor").addEventListener("click", () => mediaEditor.close());
mediaEditorForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const submit = document.querySelector("#save-media-preset");
  submit.disabled = true;
  mediaEditorResult.textContent = "Saving the preset to Skelly...";
  try {
    const source = document.querySelector("#media-edit-source").value;
    const action = (document.querySelector("#media-move-head").checked ? 1 : 0)
      | (document.querySelector("#media-move-arm").checked ? 2 : 0)
      | (document.querySelector("#media-move-torso").checked ? 4 : 0);
    const common = {
      action,
      eye: Number(document.querySelector("#media-edit-eye").value),
      head_light: editLightValues("head"),
      torso_light: editLightValues("torso"),
    };
    if (source === "pi") {
      const file = (currentPiMediaStatus?.files || []).find((item) => item.name === document.querySelector("#media-edit-name").value);
      const body = await request("/api/pi-media/edit", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          ...common,
          name: document.querySelector("#media-edit-name").value,
          display_name: document.querySelector("#pi-media-display-name").value.trim(),
          enabled: file?.enabled !== false,
          nag_response: file?.nag_response === true,
          jaw_sync: file?.generated_fseq?true:document.querySelector("#media-edit-jaw-sync").checked,
          jaw_timing_offset_ms: Number(document.querySelector("#media-edit-jaw-timing").value),
          movement_activity: document.querySelector("#media-movement-activity").value,
        }),
      });
      renderPiMediaStatus(body);
    } else {
      const body = await request("/api/media/edit", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          ...common,
          serial: Number(document.querySelector("#media-edit-serial").value),
        }),
      });
      renderMediaStatus(body);
    }
    mediaEditorResult.textContent = "Preset saved.";
    setTimeout(() => mediaEditor.close(), 500);
  } catch (error) {
    mediaEditorResult.textContent = error.message;
  } finally {
    submit.disabled = false;
  }
});

document.querySelectorAll(".apply-light").forEach((button) => {
  button.addEventListener("click", async () => {
    const block = button.closest("[data-light-channel]");
    const hex = block.querySelector(".light-color").value.slice(1);
    button.disabled = true;
    hardwareResult.textContent = "Applying light settings...";
    try {
      await request("/api/hardware/lighting", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          channel: Number(block.dataset.lightChannel),
          brightness: Number(block.querySelector(".light-brightness").value),
          r: parseInt(hex.slice(0, 2), 16),
          g: parseInt(hex.slice(2, 4), 16),
          b: parseInt(hex.slice(4, 6), 16),
          effect_mode: Number(block.querySelector(".light-mode").value),
          cycle: block.querySelector(".light-cycle").checked,
        }),
      });
      hardwareResult.textContent = "Light settings applied.";
    } catch (error) {
      hardwareResult.textContent = error.message;
    } finally {
      button.disabled = false;
    }
  });
});

operatorGestureButtons.forEach((button) => {
  button.addEventListener("click", async () => {
    const requestId = ++gestureRequestId;
    const gesture = button.dataset.operatorGesture;
    operatorGestureButtons.forEach((control) => { control.disabled = true; });
    gestureResult.textContent = gesture === "laugh"
      ? `Performing Laugh with ${voiceProvider.value === "local" ? "local audio" : `${voiceProvider.value} voice`}...`
      : `Performing ${button.textContent.trim()}...`;
    try {
      const body = await request("/api/operator/gesture", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ gesture }),
      });
      if (requestId !== gestureRequestId) return;
      if (gesture === "laugh") {
        const sourceKey = body.audio?.source || "offline_local";
        const source = sourceKey === "skelly_media"
          ? body.audio.name
          : sourceKey === "cloud_elevenlabs"
            ? "ElevenLabs"
            : sourceKey === "cloud_groq"
              ? "Groq"
              : "the Pi's offline voice";
        gestureResult.textContent = `Laugh completed using ${source}${body.dac_used ? " with jaw animation" : ""}.`;
        if (sourceKey === "cloud_elevenlabs") await refreshElevenLabsAccount();
      } else {
        gestureResult.textContent = `${button.textContent.trim()} completed.`;
      }
    } catch (error) {
      if (requestId === gestureRequestId) gestureResult.textContent = error.message;
    } finally {
      if (requestId === gestureRequestId) await refreshStatus();
    }
  });
});

stopOperatorGesture.addEventListener("click", async () => {
  ++gestureRequestId;
  stopOperatorGesture.disabled = true;
  gestureResult.textContent = "Stopping the active gesture and closing the jaw...";
  try {
    await request("/api/operator/gesture/stop", { method: "POST" });
    gestureResult.textContent = "Gesture stopped; jaw close command sent.";
  } catch (error) {
    gestureResult.textContent = error.message;
  } finally {
    await refreshStatus();
  }
});

speakerVolume.addEventListener("input", () => {
  speakerVolumeValue.textContent = `${Math.round(Number(speakerVolume.value))}%`;
});

speakerVolume.addEventListener("change", async () => {
  speakerVolume.disabled = true;
  speakerVolumeResult.textContent = "Setting Skelly's speaker volume...";
  try {
    const body = await request("/api/media/volume", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ volume: Number(speakerVolume.value) }),
    });
    renderMediaStatus(body);
    speakerVolumeResult.textContent = body.external_auto_muted
      ? "External Bluetooth is active: Skelly stays muted while this level is saved for restore."
      : `Volume set to ${speakerVolumeValue.textContent}.`;
  } catch (error) {
    speakerVolumeResult.textContent = error.message;
  } finally {
    speakerVolume.disabled = false;
  }
});

if (speakerMuteButton) {
  speakerMuteButton.addEventListener("click", async () => {
    speakerMuteButton.disabled = true;
    try {
      const externalAutoMute = currentOperationSettings?.audio_output === "external_bluetooth"
        && currentOperationSettings?.mute_skelly_speaker_on_external !== false
        && currentAudioRoute?.active === "external_bluetooth";
      if (externalAutoMute) {
        muteSkellySpeakerOnExternal.checked = false;
        const body = await saveOperationSettings();
        if (body?.settings) currentOperationSettings = body.settings;
        await refreshStatus();
        speakerVolumeResult.textContent = "Skelly speaker unmuted while External Bluetooth remains selected.";
      } else {
        const isMuted = Number(currentMediaStatus?.volume ?? speakerVolume.value) === 0;
        const restore = Math.max(1, Math.min(100, Number(currentOperationSettings?.skelly_speaker_restore_volume ?? speakerVolume.value ?? 100)));
        const target = isMuted ? restore : 0;
        const body = await request("/api/media/volume", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ volume: target }),
        });
        renderMediaStatus(body);
        speakerVolumeResult.textContent = target === 0 ? "Skelly speaker muted." : `Skelly speaker restored to ${target}%.`;
      }
    } catch (error) {
      speakerVolumeResult.textContent = error.message;
    } finally {
      speakerMuteButton.disabled = false;
      renderSpeakerMuteState();
    }
  });
}

document.querySelector("#run-diagnostics").addEventListener("click", async (event) => {
  const button = event.currentTarget;
  button.disabled = true;
  diagnostics.textContent = "Running hardware checks…";
  try {
    const report = await request("/api/diagnostics");
    const health = await request("/api/system/health");
    const summary = document.querySelector("#system-health-summary");
    summary.replaceChildren();
    (health.checks || []).forEach((check) => {
      const line = document.createElement("p");
      line.textContent = `${check.name}: ${check.ok === true ? "OK" : check.ok === false ? "Needs attention" : "Information"}. ${check.detail} ${check.ok === true ? "" : check.next_step}`;
      summary.append(line);
    });
    Object.entries(report.probes || {}).forEach(([name, probe]) => {
      const line = document.createElement("p");
      const advice = {bluetooth: "Check controller power and Bluetooth pairing.", audio: "Check audio output and speaker connection.", microphones: "Check USB microphone connection.", camera: "Check camera cable and configured device.", network: "Check WiFi or Ethernet.", usa_service: "Check the USA service installation.", nginx: "Check the nginx installation and configuration."};
      line.textContent = `${name}: ${report.system?.simulation ? "Simulation — not probed" : probe.ok ? "OK" : probe.available ? "Needs attention" : "Unavailable"}. ${probe.ok || report.system?.simulation ? "" : advice[name] || "View advanced details below."}`;
      summary.append(line);
    });
    diagnostics.textContent = JSON.stringify(report, null, 2);
  } catch (error) {
    diagnostics.textContent = error.message;
  } finally {
    button.disabled = false;
  }
});

document.querySelectorAll("[data-hardware-action]").forEach((button) => {
  button.addEventListener("click", async () => {
    button.disabled = true;
    hardwareResult.textContent = "Sending hardware command...";
    try {
      const options = { method: "POST", headers: { "Content-Type": "application/json" } };
      if (button.dataset.body) options.body = button.dataset.body;
      await request(button.dataset.hardwareAction, options);
      await refreshStatus();
      hardwareResult.textContent = button.dataset.success || "Hardware command accepted.";
    } catch (error) {
      hardwareResult.textContent = error.message;
    } finally {
      button.disabled = false;
    }
  });
});

const factoryEyeNames = [
  "Blue", "Hazel", "Green", "Brown", "Red", "Gray",
  "Yellow cat", "Orange cat", "Spiral", "Fire", "Star", "Skull",
  "Fireworks", "American flag", "Hearts", "Clover", "Snowflake", "Confetti",
];

function selectMediaEye(index) {
  document.querySelector("#media-edit-eye").value = String(index);
  document.querySelectorAll("#media-edit-eye-choices button").forEach((choice) => {
    choice.setAttribute("aria-pressed", String(choice.dataset.eye === String(index)));
  });
}

for (let index = 1; index <= 18; index += 1) {
  const choice = document.createElement("button");
  choice.type = "button";
  choice.className = "secondary media-eye-choice";
  choice.dataset.eye = String(index);
  choice.setAttribute("aria-label", `${index} · ${factoryEyeNames[index - 1]}`);
  choice.setAttribute("aria-pressed", String(index === 1));
  choice.title = `${index} · ${factoryEyeNames[index - 1]}`;
  const preview = document.createElement("img");
  preview.src = `/static/eye_icon_${index}.png`;
  preview.alt = "";
  preview.width = 26;
  preview.height = 26;
  choice.append(preview);
  choice.addEventListener("click", () => selectMediaEye(index));
  document.querySelector("#media-edit-eye-choices").append(choice);
  const button = document.createElement("button");
  button.type = "button";
  button.className = "secondary eye-choice";
  button.title = `Set ${factoryEyeNames[index - 1]} eyes`;
  const thumbnail = document.createElement("img");
  thumbnail.src = `/static/eye_icon_${index}.png`;
  thumbnail.alt = "";
  const eyeLabel = document.createElement("span");
  eyeLabel.textContent = factoryEyeNames[index - 1];
  const eyeNumber = document.createElement("small");
  eyeNumber.textContent = String(index);
  button.replaceChildren(thumbnail, eyeLabel, eyeNumber);
  button.addEventListener("click", async () => {
    button.disabled = true;
    hardwareResult.textContent = `Setting factory eye icon ${index}...`;
    try {
      await request("/api/hardware/eye-index", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ index }),
      });
      await refreshStatus();
      hardwareResult.textContent = `Factory eye icon ${index} selected.`;
    } catch (error) {
      hardwareResult.textContent = error.message;
    } finally {
      button.disabled = false;
    }
  });
  document.querySelector("#eye-index-controls").append(button);
}

document.querySelector("#hardware-discover").addEventListener("click", async (event) => {
  const button = event.currentTarget;
  button.disabled = true;
  hardwareDiscovery.textContent = "Scanning nearby BLE devices for eight seconds...";
  try {
    const body = await request("/api/hardware/discover", { method: "POST" });
    if (!body.devices.length) {
      hardwareDiscovery.textContent = "No Skelly or Lily device was found.";
    } else {
      hardwareAddress.value = body.devices[0].address;
      hardwareDiscovery.textContent = body.devices
        .map((item) => `${item.name} - ${item.address} (${item.rssi} dBm)`)
        .join(" | ");
    }
  } catch (error) {
    hardwareDiscovery.textContent = error.message;
  } finally {
    button.disabled = false;
  }
});

async function discoverSetupDevices() {
  setupRescanDevice.disabled = true;
  setupConnectDevice.disabled = true;
  setupDeviceSelect.replaceChildren(new Option("Scanning nearby props…", ""));
  setupDiscoveryResult.textContent = "Scanning for compatible Skelly and Lily controllers for eight seconds…";
  try {
    const body = await request("/api/hardware/discover", { method: "POST" });
    setupDeviceSelect.replaceChildren();
    if (!body.devices.length) {
      setupDeviceSelect.append(new Option("No compatible prop found", ""));
      setupDiscoveryResult.textContent = "Nothing was found. Confirm the prop is powered on, then scan again.";
      return;
    }
    body.devices.forEach((device) => {
      const signal = Number.isFinite(device.rssi) ? ` · ${device.rssi} dBm` : "";
      setupDeviceSelect.append(new Option(`${device.name} · ${device.address}${signal}`, device.address));
    });
    hardwareAddress.value = setupDeviceSelect.value;
    setupConnectDevice.disabled = false;
    setupDiscoveryResult.textContent = body.devices.length === 1
      ? "One compatible prop found. Select Connect to save it to this Pi."
      : `${body.devices.length} compatible props found. Choose the correct one before connecting.`;
  } catch (error) {
    setupDeviceSelect.replaceChildren(new Option("Bluetooth scan unavailable", ""));
    setupDiscoveryResult.textContent = error.message;
  } finally {
    setupRescanDevice.disabled = false;
  }
}

setupDeviceSelect.addEventListener("change", () => {
  hardwareAddress.value = setupDeviceSelect.value;
  setupConnectDevice.disabled = !setupDeviceSelect.value;
});

setupRescanDevice.addEventListener("click", discoverSetupDevices);

setupConnectDevice.addEventListener("click", async () => {
  if (!setupDeviceSelect.value) return;
  hardwareAddress.value = setupDeviceSelect.value;
  await connectToSkelly(setupConnectDevice, setupDiscoveryResult);
});

async function connectToSkelly(button, resultElement) {
  button.disabled = true;
  resultElement.textContent = "Connecting to Skelly over Bluetooth...";
  try {
    await request("/api/hardware/connect", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ address: hardwareAddress.value.trim() || null }),
    });
    await refreshStatus();
    resultElement.textContent = "Skelly connected. Motors remain safely disarmed until a mode starts.";
    if (resultElement !== hardwareResult) hardwareResult.textContent = "BLE connected. Motors remain disarmed.";
  } catch (error) {
    resultElement.textContent = error.message;
  } finally {
    if (headerPropStatus.textContent !== "connected") button.disabled = false;
  }
}

topConnectSkelly.addEventListener("click", async () => {
  if (topConnectSkelly.dataset.connected !== "true") {
    await connectToSkelly(topConnectSkelly, topConnectResult);
    return;
  }
  topConnectSkelly.disabled = true;
  topConnectResult.textContent = "Disconnecting Skelly...";
  try {
    await request("/api/hardware/disconnect", { method: "POST" });
    topConnectResult.textContent = "Skelly disconnected.";
    await refreshStatus();
  } catch (error) {
    topConnectResult.textContent = error.message;
  } finally {
    topConnectSkelly.disabled = false;
  }
});

document.querySelector("#hardware-connect").addEventListener("click", async (event) => {
  await connectToSkelly(event.currentTarget, hardwareResult);
});

document.querySelector("#hardware-disconnect").addEventListener("click", async (event) => {
  const button = event.currentTarget;
  button.disabled = true;
  try {
    await request("/api/hardware/disconnect", { method: "POST" });
    await refreshStatus();
    hardwareResult.textContent = "BLE disconnected.";
  } catch (error) {
    hardwareResult.textContent = error.message;
  } finally {
    button.disabled = false;
  }
});

async function refreshConnectionNetwork() {
  const target = document.querySelector("#connection-network-info");
  try {
    const body = await request("/api/system/network-info");
    target.replaceChildren();
    const field = (name,value) => {
      const cell=document.createElement("div"); const label=document.createElement("span");
      label.className="label"; label.textContent=name;
      const text=document.createElement("strong"); text.textContent=value || "Unavailable";
      cell.append(label,text); target.append(cell);
    };
    field("Hostname",body.hostname);
    for (const adapter of body.interfaces || []) {
      field(adapter.primary ? "Active adapter" : "Adapter",adapter.name);
      field("IP address",adapter.ip_addresses.join(" · "));
      field("MAC address",adapter.mac_address);
    }
    if (body.gateway) field("Gateway",body.gateway);
    field("Network status",body.error || (body.interfaces?.length ? body.selection : "No active network address found"));
  } catch (error) { target.textContent=error.message; }
}
document.querySelector("#refresh-network-info").addEventListener("click",refreshConnectionNetwork);
document.querySelector("#manage-connections-details").addEventListener("toggle",(event) => {
  if (event.currentTarget.open) refreshConnectionNetwork();
});

let speakerRepairBusy = false;
let speakerRepairLastState = "idle";
const repairSpeakerButton = document.querySelector("#repair-skelly-speaker");
const speakerRepairResult = document.querySelector("#speaker-repair-result");
const repairSpeakerDialog = document.querySelector("#repair-speaker-confirmation");
function renderSpeakerManagement(audio, management = null) {
  if (!audio) return;
  const ready = Boolean(audio.connected && audio.sink_ready && audio.sink_id);
  const fields = { identity: audio.device_name ? `${audio.device_name} (known record; live scan during repair)` : "Not identified; discovery required",
    address: audio.address || "Unknown", paired: audio.paired ? "Yes" : "No", trusted: audio.trusted ? "Yes" : "No",
    connected: audio.connected ? "Yes" : "No", sink: ready ? `Ready (${audio.sink_id})` : "Not ready",
    selected: management?.selected_output || currentAudioRoute?.preferred || "Unknown",
    route: management?.routing?.active || currentAudioRoute?.active || "Unknown" };
  Object.entries(fields).forEach(([key,value]) => { document.querySelector(`[data-speaker-field="${key}"]`).textContent = value; });
  if (management?.repair) speakerRepairLastState = management.repair.state;
  const busy = speakerRepairBusy || management?.repair?.state === "repairing";
  repairSpeakerButton.disabled = busy;
  if (!busy && speakerRepairLastState === "succeeded") speakerRepairResult.textContent = ready
    ? "Speaker repair completed; current audio sink is ready."
    : "Speaker repair previously completed; the current speaker audio route is not ready. Refresh status or retry repair.";
  else if (!busy && management?.repair?.message) speakerRepairResult.textContent = management.repair.message;
}
document.querySelector("#refresh-speaker-management").addEventListener("click", async () => {
  try { const body = await request("/api/audio/speaker-management"); renderSpeakerManagement(body.speaker, body); }
  catch (error) { speakerRepairResult.textContent = error.message; }
});
repairSpeakerButton.addEventListener("click", () => { repairSpeakerDialog.returnValue = "cancel"; repairSpeakerDialog.showModal(); });
repairSpeakerDialog.addEventListener("close", async () => {
  if (repairSpeakerDialog.returnValue !== "repair" || speakerRepairBusy) return;
  speakerRepairBusy = true; repairSpeakerButton.disabled = true;
  speakerRepairResult.textContent = "Discovering and repairing only the Skelly speaker. This may take a few minutes…";
  try {
    const body = await request("/api/audio/repair-speaker", {method:"POST", body:JSON.stringify({confirm:"repair-speaker"})});
    speakerRepairLastState = body.repair.state;
    speakerRepairBusy = false;
    renderSpeakerManagement(body.speaker, body);
    await refreshStatus();
  } catch (error) { speakerRepairLastState = "failed"; speakerRepairResult.textContent = error.message; }
  finally { speakerRepairBusy = false; repairSpeakerButton.disabled = false; }
});

const speakerPin = document.querySelector("#speaker-pairing-pin");
const speakerPinResult = document.querySelector("#speaker-pin-result");
const saveSpeakerPin = document.querySelector("#save-speaker-pin");
document.querySelector("#show-speaker-pin").addEventListener("click", (event) => {
  const show = speakerPin.type === "password";
  speakerPin.type = show ? "text" : "password";
  event.currentTarget.textContent = show ? "Hide" : "Show";
  event.currentTarget.setAttribute("aria-pressed", String(show));
});
request("/api/audio/speaker-pin").then((body) => {
  speakerPin.placeholder = body.configured ? "Saved PIN (enter to replace)" : "1234";
}).catch(() => {});
saveSpeakerPin.addEventListener("click", async () => {
  if (!/^[0-9]{4,16}$/.test(speakerPin.value)) {
    speakerPinResult.textContent = "Use 4–16 digits for the speaker pairing PIN";
    return;
  }
  saveSpeakerPin.disabled = true;
  try {
    await request("/api/audio/speaker-pin", {method:"POST", body:JSON.stringify({pin:speakerPin.value})});
    speakerPin.value = "";
    speakerPin.type = "password";
    document.querySelector("#show-speaker-pin").textContent = "Show";
    document.querySelector("#show-speaker-pin").setAttribute("aria-pressed", "false");
    speakerPin.placeholder = "Saved PIN (enter to replace)";
    delete speakerResult.dataset.pairingError;
    speakerPinResult.textContent = "Speaker pairing PIN saved.";
  } catch (error) { speakerPinResult.textContent = error.message; }
  finally { saveSpeakerPin.disabled = false; }
});
function speakerPairingError(message) {
  return /AuthenticationCanceled|AuthenticationFailed|AuthenticationRejected/i.test(message)
    ? "Speaker pairing failed. If you changed the prop’s pairing PIN, save the matching PIN."
    : message;
}

speakerConnect.addEventListener("click", async () => {
  delete speakerResult.dataset.pairingError;
  speakerConnect.disabled = true;
  speakerResult.dataset.busy = "1";
  speakerResult.textContent = "Enabling Live Mode and connecting the Skelly speaker...";
  try {
    const audio = await request("/api/audio/prepare-connect", { method: "POST" });
    renderAudioStatus(audio);
    speakerResult.textContent = audio.sink_ready
      ? "Skelly speaker connected; audio sink ready."
      : audio.last_error || "Speaker connected, but its Pi audio route is not ready yet.";
    await refreshStatus();
  } catch (error) {
    const message = speakerPairingError(error.message);
    if (/pairing PIN/.test(message)) speakerResult.dataset.pairingError = message;
    speakerResult.textContent = message;
    await refreshAudioStatus().catch(() => {});
  } finally {
    delete speakerResult.dataset.busy;
  }
});

speakerDisconnect.addEventListener("click", async () => {
  speakerDisconnect.disabled = true;
  speakerResult.textContent = "Disconnecting the Skelly speaker...";
  try {
    const audio = await request("/api/audio/disconnect", { method: "POST" });
    renderAudioStatus(audio);
    speakerResult.textContent = "Skelly speaker disconnected.";
    await refreshStatus();
  } catch (error) {
    speakerResult.textContent = error.message;
    await refreshAudioStatus().catch(() => {});
  }
});

dacArm.addEventListener("click", async () => {
  dacArm.disabled = true;
  dacResult.textContent = "Arming DAC safety interlock; no packet is sent yet...";
  try {
    await request("/api/dac/arm", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ enabled: true }),
    });
    await refreshStatus();
    dacResult.textContent = "DAC armed. A deliberate slider or center command will start E1.31 output.";
  } catch (error) {
    dacResult.textContent = error.message;
    dacArm.disabled = false;
  }
});

dacRelease.addEventListener("click", async () => {
  dacRelease.disabled = true;
  try {
    await request("/api/dac/release", { method: "POST" });
    await refreshStatus();
    dacResult.textContent = "DAC stream released for xLights/FPP.";
  } catch (error) {
    dacResult.textContent = error.message;
  } finally {
    dacRelease.disabled = false;
  }
});

dacCenter.addEventListener("click", async () => {
  dacCenter.disabled = true;
  dacResult.textContent = "Sending the configured center positions and closing the jaw...";
  try {
    await request("/api/dac/center", { method: "POST" });
    await refreshStatus();
    dacResult.textContent = "Configured center positions are streaming.";
  } catch (error) {
    dacResult.textContent = error.message;
  } finally {
    await refreshStatus();
  }
});

async function setJaw(open) {
  dacJawOpen.disabled = true;
  dacJawClose.disabled = true;
  const value = open ? 255 : 0;
  dacResult.textContent = open ? "Opening jaw..." : "Closing jaw...";
  try {
    await request("/api/dac/position", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ jaw: value }),
    });
    dacResult.textContent = open ? "Jaw is open." : "Jaw is closed.";
  } catch (error) {
    dacResult.textContent = error.message;
  } finally {
    await refreshStatus();
  }
}

dacJawOpen.addEventListener("click", () => setJaw(true));
dacJawClose.addEventListener("click", () => setJaw(false));

Object.entries(dacSliders).forEach(([name, slider]) => {
  slider.addEventListener("input", () => {
    dacValueOutputs[name].textContent = slider.value;
  });
  slider.addEventListener("change", async () => {
    slider.disabled = true;
    const value = Number(slider.value);
    dacResult.textContent = `Sending ${name} value ${value}...`;
    try {
      await request("/api/dac/position", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ [name]: value }),
      });
      dacResult.textContent = `${name} is streaming at ${value}.`;
    } catch (error) {
      dacResult.textContent = error.message;
    } finally {
      await refreshStatus();
    }
  });
});

document.querySelector("#elevenlabs-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const submitButton = event.currentTarget.querySelector("button[type='submit']");
  const apiKeyInput = document.querySelector("#elevenlabs-api-key");
  submitButton.disabled = true;
  elevenlabsResult.textContent = "Validating with ElevenLabs…";
  try {
    const payload = { api_key: apiKeyInput.value };
    await request("/api/setup/elevenlabs", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    apiKeyInput.value = "";
    await refreshStatus();
    await refreshProviderStatus();
    await refreshElevenLabsAccount();
    elevenlabsResult.textContent = "Key validated and saved locally for text-to-speech.";
  } catch (error) {
    elevenlabsResult.textContent = error.message;
  } finally {
    submitButton.disabled = false;
  }
});

document.querySelectorAll("[data-provider-preset]").forEach((button) => {
  button.addEventListener("click", () => {
    const preset = button.dataset.providerPreset;
    if (preset === "offline") {
      brainProvider.value = "local";
      voiceProvider.value = "local";
    } else if (preset === "cloud") {
      brainProvider.value = "groq";
      voiceProvider.value = "groq";
      groqVoice.value = "troy";
      groqVoiceStyle.value = "cartoon_skeleton_villain";
    } else {
      brainProvider.value = "groq";
      voiceProvider.value = "elevenlabs";
      elevenlabsModel.value = "eleven_v3";
      elevenlabsSpeed.value = "0.85";
      elevenlabsVolume.value = "85";
      jawActivity.value = "35";
    }
    updateProviderHelp();
    providerResult.textContent = "Preset selected. Save the choices to activate it.";
  });
});

copyVoicePrompt.addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText(voiceDesignPrompt.value);
  } catch {
    voiceDesignPrompt.select();
    document.execCommand("copy");
    window.getSelection()?.removeAllRanges();
  }
  copyVoicePromptResult.textContent = "Voice Design prompt copied.";
});

[brainProvider, voiceProvider, elevenlabsModel].forEach((control) => {
  control.addEventListener("change", () => {
    updateProviderHelp();
    if (control === voiceProvider && voiceProvider.value === "elevenlabs") refreshElevenLabsAccount();
  });
});

elevenlabsVoiceSelect?.addEventListener("change", () => {
  elevenlabsVoiceId.value = elevenlabsVoiceSelect.value;
});
elevenlabsVoiceId?.addEventListener("input", () => {
  const match = [...(elevenlabsVoiceSelect?.options || [])].find((option) => option.value === elevenlabsVoiceId.value.trim());
  if (match) elevenlabsVoiceSelect.value = match.value;
});
refreshElevenlabsAccount?.addEventListener("click", refreshElevenLabsAccount);

[
  [localSpeed, "#local-speed-value", ""],
  [localPitch, "#local-pitch-value", ""],
  [localGap, "#local-gap-value", ""],
  [elevenlabsSpeed, "#elevenlabs-speed-value", "×"],
  [elevenlabsVolume, "#elevenlabs-volume-value", "%"],
  [speakerPreroll, "#speaker-preroll-value", " ms"],
].forEach(([control, outputSelector, suffix]) => {
  control.addEventListener("input", () => {
    document.querySelector(outputSelector).textContent = `${control.value}${suffix}`;
  });
});

function renderJawActivity() {
  const value = Number(jawActivity.value);
  const description = value === 0
    ? "off"
    : value <= 35
      ? "calm"
      : value <= 70
        ? "balanced"
        : "lively";
  document.querySelector("#jaw-activity-value").textContent = `${value}% · ${description}`;
}

jawActivity.addEventListener("input", renderJawActivity);

async function saveProviderChoices() {
  return request("/api/providers/settings", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(providerPayload()),
  });
}

providerForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const submit = event.submitter;
  if (submit) submit.disabled = true;
  providerResult.textContent = "Saving AI and voice choices...";
  try {
    await saveProviderChoices();
    await refreshProviderStatus();
    await refreshBrainStatus();
    providerResult.textContent = "AI and voice choices saved. Conversation context was reset.";
  } catch (error) {
    providerResult.textContent = error.message;
  } finally {
    if (submit) submit.disabled = false;
  }
});

previewVoice.addEventListener("click", async () => {
  previewVoice.disabled = true;
  providerResult.textContent = `Preparing ${voiceProvider.value} voice preview...`;
  try {
    await saveProviderChoices();
    const body = await request("/api/voice/preview", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text: "Welcome, brave visitor. Skelly is awake!" }),
    });
    const tuning = body.voice_model
      ? `; speed ${body.voice_speed}×; volume ${body.voice_volume_percent}%`
      : "";
    providerResult.textContent = `Confirmed ${body.voice_provider} voice: ${body.engine}${tuning}; Bluetooth wake-up ${body.speaker_preroll_ms} ms.`;
    if (voiceProvider.value === "elevenlabs") await refreshElevenLabsAccount();
  } catch (error) {
    providerResult.textContent = `Selected voice could not play: ${error.message}`;
  } finally {
    previewVoice.disabled = false;
  }
});

document.querySelector("#groq-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const submit = event.currentTarget.querySelector("button[type='submit']");
  const key = document.querySelector("#groq-api-key");
  submit.disabled = true;
  groqResult.textContent = "Validating the key without generating anything...";
  try {
    await request("/api/setup/groq", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ api_key: key.value }),
    });
    key.value = "";
    await refreshStatus();
    await refreshProviderStatus();
        groqResult.textContent = "Groq key validated and saved only on this Pi.";
  } catch (error) {
    groqResult.textContent = error.message;
  } finally {
    submit.disabled = false;
  }
});

document.querySelector("#analyze-camera").addEventListener("click", async (event) => {
  const button = event.currentTarget;
  button.disabled = true;
  cameraResult.textContent = "Capturing and analyzing locally…";
  try {
    const response = await fetch(`/api/sensors/camera/frame.jpg?t=${Date.now()}`);
    if (!response.ok) {
      const body = await response.json();
      throw new Error(body.detail || `Camera analysis failed (${response.status})`);
    }
    const image = await response.blob();
    if (cameraObjectUrl) URL.revokeObjectURL(cameraObjectUrl);
    cameraObjectUrl = URL.createObjectURL(image);
    cameraFrame.src = cameraObjectUrl;
    cameraFrame.hidden = false;
    cameraPlaceholder.hidden = true;
    await refreshSensorStatus();
    cameraResult.textContent = "Frame analyzed locally on the Pi.";
  } catch (error) {
    cameraResult.textContent = error.message;
  } finally {
    button.disabled = false;
  }
});

document.querySelector("#sample-microphone").addEventListener("click", async (event) => {
  const button = event.currentTarget;
  button.disabled = true;
  microphoneResult.textContent = "Recording one second locally—speak now…";
  try {
    renderSensorStatus(await request("/api/sensors/microphone/sample", { method: "POST" }));
    microphonePlayback.src = `/api/sensors/microphone/last.wav?t=${Date.now()}`;
    microphonePlayback.hidden = false;
    microphoneResult.textContent = "Sample analyzed. Press play to verify microphone quality.";
  } catch (error) {
    microphoneResult.textContent = error.message;
  } finally {
    button.disabled = false;
  }
});

transcribeMicrophone.addEventListener("click", async () => {
  transcribeMicrophone.disabled = true;
  microphoneResult.textContent = "Recording five seconds—speak a complete sentence now…";
  try {
    const body = await request("/api/sensors/microphone/transcribe", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ duration_seconds: 5 }),
    });
    renderSensorStatus(body);
    microphonePlayback.src = `/api/sensors/microphone/last.wav?t=${Date.now()}`;
    microphonePlayback.hidden = false;
    microphoneResult.textContent = "Speech transcribed entirely on the Pi.";
  } catch (error) {
    microphoneResult.textContent = error.message;
  } finally {
    transcribeMicrophone.disabled = false;
  }
});

startPerception.addEventListener("click", async () => {
  startPerception.disabled = true;
  perceptionResult.textContent = "Preparing AI Mode...";
  try {
    const body = await request("/api/operation/start", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ mode: "ai" }),
    });
    renderStatus(body);
    await refreshPerceptionStatus();
    perceptionResult.textContent = "AI Mode is watching for a visitor. Speak naturally after you are detected.";
  } catch (error) {
    perceptionResult.textContent = error.message;
    startPerception.disabled = false;
  }
});

stopPerception.addEventListener("click", async () => {
  stopPerception.disabled = true;
  perceptionResult.textContent = "Stopping AI Mode...";
  try {
    renderStatus(await request("/api/operation/stop", { method: "POST" }));
    await refreshPerceptionStatus();
    perceptionResult.textContent = "AI Mode stopped.";
  } catch (error) {
    perceptionResult.textContent = error.message;
  }
});

document.querySelector("#clear-perception-events").addEventListener("click", async () => {
  try {
    renderPerceptionStatus(await request("/api/perception/events/clear", { method: "POST" }));
    perceptionResult.textContent = "Local event log cleared.";
  } catch (error) {
    perceptionResult.textContent = error.message;
  }
});

brainTestForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  brainBusy = true;
  brainTestButton.disabled = true;
  brainVoiceButton.disabled = true;
  brainResult.textContent = "Sending the operator's line to Skelly...";
  try {
    const body = await request("/api/operator/speak", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text: brainTestInput.value }),
    });
    renderManualResult(body);
    brainTestInput.value = "";
    await refreshStatus();
  } catch (error) {
    brainResult.textContent = error.message;
  } finally {
    brainBusy = false;
    brainTestButton.disabled = false;
    brainVoiceButton.disabled = !manualMicrophoneEnabled.checked;
  }
});

async function captureOperatorCameraSnapshot() {
  if (!manualCameraEnabled.checked) {
    operatorCameraResult.textContent = "Camera is disabled in Operator Mode.";
    return false;
  }
  operatorCameraResult.textContent = "Capturing what the visitor camera sees...";
  try {
    const response = await fetch(`/api/sensors/camera/frame.jpg?t=${Date.now()}`);
    if (!response.ok) {
      const body = await response.json();
      throw new Error(body.detail || `Camera snapshot failed (${response.status})`);
    }
    const image = await response.blob();
    if (operatorCameraObjectUrl) URL.revokeObjectURL(operatorCameraObjectUrl);
    operatorCameraObjectUrl = URL.createObjectURL(image);
    operatorCameraFrame.src = operatorCameraObjectUrl;
    operatorCameraFrame.hidden = false;
    operatorCameraPlaceholder.hidden = true;
    operatorCameraResult.textContent = "Snapshot captured when listening began.";
    return true;
  } catch (error) {
    operatorCameraResult.textContent = `Snapshot unavailable: ${error.message}`;
    return false;
  }
}

async function performOperatorListeningPose() {
  if (!operatorListenGestureAvailable) return false;
  try {
    await request("/api/operator/gesture", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ gesture: "listen" }),
    });
    return true;
  } catch (error) {
    gestureResult.textContent = `Listening pose unavailable: ${error.message}`;
    return false;
  }
}

brainVoiceButton.addEventListener("click", async () => {
  brainBusy = true;
  brainVoiceButton.disabled = true;
  brainTestButton.disabled = true;
  brainResult.textContent = "Capturing the visitor and recording for five seconds...";
  const snapshotPromise = captureOperatorCameraSnapshot();
  const listeningPosePromise = performOperatorListeningPose();
  try {
    const body = await request("/api/sensors/microphone/transcribe", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ duration_seconds: 5 }),
    });
    const [snapshotCaptured, listeningPoseUsed] = await Promise.all([
      snapshotPromise,
      listeningPosePromise,
    ]);
    const microphone = body.microphone || {};
    brainHeardText.textContent = microphone.transcript || "No sentence recognized.";
    const capturedNote = snapshotCaptured ? " Camera snapshot captured." : "";
    const poseNote = listeningPoseUsed ? " Listening pose sent." : "";
    brainResult.textContent = microphone.transcript
      ? "Visitor transcript captured for the operator. Skelly did not answer automatically."
      : "No visitor sentence was recognized; try again.";
    brainResult.textContent += capturedNote + poseNote;
    await refreshStatus();
  } catch (error) {
    await Promise.all([snapshotPromise, listeningPosePromise]);
    brainResult.textContent = error.message;
  } finally {
    brainBusy = false;
    brainVoiceButton.disabled = !manualMicrophoneEnabled.checked;
    brainTestButton.disabled = false;
  }
});

brainResetButton.addEventListener("click", async () => {
  brainBusy = true;
  brainResetButton.disabled = true;
  try {
    brainHeardText.textContent = "No voice question recorded yet.";
    brainResult.textContent = "Visitor transcript cleared.";
  } catch (error) {
    brainResult.textContent = error.message;
  } finally {
    brainBusy = false;
    brainResetButton.disabled = false;
  }
});

function renderUpdateStatus(body) {
  updateVersion.textContent = `version ${body.current_version}`;
  updateVersion.classList.toggle("neutral", !body.update_available);
  updateResult.textContent = body.message;
  const connectivity = body.connectivity || {};
  document.querySelector("#github-connectivity").textContent = `GitHub: ${connectivity.reachable === true ? "reachable" : connectivity.reachable === false ? "unreachable" : "not checked"}. Latest stable: ${connectivity.stable || "unknown"}. Latest beta: ${connectivity.beta || "unknown"}. Last successful check: ${connectivity.last_success ? new Date(connectivity.last_success).toLocaleString() : "never"}. ${connectivity.error || ""}`;
  const betaEnabled = body.channel === "beta";
  if (updateChannelBadge) {
    updateChannelBadge.textContent = betaEnabled ? "BETA" : "Stable";
    updateChannelBadge.classList.toggle("neutral", !betaEnabled);
  }
  if (updateChannelHelp) {
    updateChannelHelp.textContent = betaEnabled
      ? "Beta releases are enabled on this controller."
      : "Stable is recommended for normal use.";
  }
  if (enableBetaChannel) enableBetaChannel.hidden = betaEnabled;
  if (useStableChannel) useStableChannel.hidden = !betaEnabled;
  if (returnStableUpdate) {
    returnStableUpdate.hidden = !body.return_to_stable_available;
    returnStableUpdate.textContent = "Return to Stable";
  }
  installUpdate.hidden = !body.update_available || !body.installable;
  installUpdate.dataset.version = body.latest_version || "";
  const rollback = body.rollback || {};
  rollbackUpdate.hidden = !rollback.available;
  rollbackUpdate.dataset.version = rollback.previous_version || "";
  if (rollback.available) rollbackUpdate.textContent = `Roll back to ${rollback.previous_version}`;
  downloadUpdate.hidden = !body.update_available || !body.release_notes_url;
  if (!downloadUpdate.hidden) {
    downloadUpdate.href = body.release_notes_url;
    downloadUpdate.textContent = "View release notes";
  }
  updateAvailableBadge.hidden = !body.update_available;
  if (body.update_available) updateAvailableBadge.textContent = `USA ${body.latest_version} available`;
  const installation = body.installation || {};
  if (["downloading", "staged", "installing", "rolling_back"].includes(installation.state)) {
    updateResult.textContent = installation.message || "Installing update…";
    installUpdate.disabled = true;
    rollbackUpdate.disabled = true;
    checkForUpdates.disabled = true;
    monitorUpdateInstallation();
  } else if (installation.state === "failed") {
    updateResult.textContent = installation.message || body.message;
  } else if (["succeeded", "rolled_back"].includes(installation.state)) {
    const installationVersion = String(installation.version || "");
    if (installationVersion && installationVersion === String(body.current_version || "")) {
      updateResult.textContent = installation.message || body.message;
    }
  }
}

async function refreshUpdateStatus(check = false) {
  const body = await request(check ? "/api/update/check" : "/api/update/status", {
    method: check ? "POST" : "GET",
  });
  renderUpdateStatus(body);
}

enableBetaChannel?.addEventListener("click", async () => {
  const confirmed = window.confirm(
    "Enable Beta releases on this controller?\n\nBeta builds may contain unfinished features or bugs. Stable remains the recommended channel."
  );
  if (!confirmed) return;
  enableBetaChannel.disabled = true;
  try {
    const body = await request("/api/update/channel", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ channel: "beta", acknowledged: true }),
    });
    renderUpdateStatus(body);
  } catch (error) {
    updateResult.textContent = error.message;
  } finally {
    enableBetaChannel.disabled = false;
  }
});

useStableChannel?.addEventListener("click", async () => {
  useStableChannel.disabled = true;
  try {
    const body = await request("/api/update/channel", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ channel: "stable", acknowledged: true }),
    });
    renderUpdateStatus(body);
  } catch (error) {
    updateResult.textContent = error.message;
  } finally {
    useStableChannel.disabled = false;
  }
});

returnStableUpdate?.addEventListener("click", async () => {
  const confirmed = window.confirm(
    "Return this controller to the current Stable release?\n\nUSA will download the published Stable package and restart."
  );
  if (!confirmed) return;
  returnStableUpdate.disabled = true;
  installUpdate.disabled = true;
  checkForUpdates.disabled = true;
  updateResult.textContent = "Downloading and verifying the current Stable release…";
  try {
    const status = await request("/api/update/return-stable", { method: "POST" });
    updateResult.textContent = status.message || "Returning to Stable…";
    await monitorUpdateInstallation();
  } catch (error) {
    updateResult.textContent = error.message;
    returnStableUpdate.disabled = false;
    installUpdate.disabled = false;
    checkForUpdates.disabled = false;
  }
});

checkForUpdates.addEventListener("click", async () => {
  checkForUpdates.disabled = true;
  updateResult.textContent = "Checking the configured release channel...";
  try {
    await refreshUpdateStatus(true);
  } catch (error) {
    updateResult.textContent = error.message;
  } finally {
    checkForUpdates.disabled = false;
  }
});

updateAvailableBadge.addEventListener("click", () => {
  selectDashboardTab("diagnostics");
  document.querySelector("#software-update-section-details").open = true;
  document.querySelector("#software-update-section").scrollIntoView({ behavior: "smooth" });
});

async function monitorUpdateInstallation() {
  if (updateMonitorActive) return;
  updateMonitorActive = true;
  try {
    for (let attempt = 0; attempt < 600; attempt += 1) {
      await new Promise((resolve) => setTimeout(resolve, 3000));
      try {
        const status = await request("/api/update/install-status");
        updateResult.textContent = status.message || "Installing update…";
        if (["succeeded", "rolled_back"].includes(status.state)) {
          installUpdate.disabled = true;
          rollbackUpdate.disabled = true;
          checkForUpdates.disabled = false;
          if (status.state === "succeeded") updateAvailableBadge.hidden = true;
          setTimeout(() => window.location.reload(), 1800);
          return;
        }
        if (status.state === "failed") {
          installUpdate.disabled = false;
          rollbackUpdate.disabled = false;
          checkForUpdates.disabled = false;
          return;
        }
      } catch {
        // The dashboard briefly disappears while the updated service restarts.
        updateResult.textContent = "USA is restarting to finish the update…";
      }
    }
    updateResult.textContent = "The update is still running. Reopen Diagnostics to check its status.";
    checkForUpdates.disabled = false;
  } finally {
    updateMonitorActive = false;
  }
}

installUpdate.addEventListener("click", async () => {
  const version = installUpdate.dataset.version || "the new release";
  if (!window.confirm(`Install USA ${version} now? The dashboard will restart automatically.`)) return;
  installUpdate.disabled = true;
  checkForUpdates.disabled = true;
  updateResult.textContent = `Downloading and verifying USA ${version}…`;
  try {
    const status = await request("/api/update/install", { method: "POST" });
    updateResult.textContent = status.message || "The verified update is starting…";
    await monitorUpdateInstallation();
  } catch (error) {
    updateResult.textContent = error.message;
    installUpdate.disabled = false;
    checkForUpdates.disabled = false;
  }
});

rollbackUpdate.addEventListener("click", async () => {
  const version = rollbackUpdate.dataset.version || "the previous release";
  const confirmed = window.confirm(
    `Roll back to USA ${version}? Saved settings, API keys, WiFi, and character preferences will be preserved. The dashboard will restart automatically.`
  );
  if (!confirmed) return;
  rollbackUpdate.disabled = true;
  installUpdate.disabled = true;
  checkForUpdates.disabled = true;
  updateResult.textContent = `Preparing rollback to USA ${version}…`;
  try {
    const status = await request("/api/update/rollback", { method: "POST" });
    updateResult.textContent = status.message || `Rolling back to USA ${version}…`;
    await monitorUpdateInstallation();
  } catch (error) {
    updateResult.textContent = error.message;
    rollbackUpdate.disabled = false;
    installUpdate.disabled = false;
    checkForUpdates.disabled = false;
  }
});

async function refreshSshStatus() {
  try {
    const body = await request("/api/system/ssh");
    sshStatus.textContent = body.enabled ? "enabled" : "disabled";
    sshStatus.classList.toggle("neutral", !body.enabled);
  } catch {
    sshStatus.textContent = "image only";
    sshStatus.classList.add("neutral");
  }
}

document.querySelector("#ssh-enable-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  sshResult.textContent = "Enabling private support access…";
  try {
    const body = await request("/api/system/ssh/enable", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ password: sshPassword.value, persistent: sshPersistent.checked }),
    });
    sshPassword.value = "";
    sshResult.textContent = body.enabled
      ? `SSH enabled${sshPersistent.checked ? " until disabled" : " for 30 minutes"}. Connect with ssh ${body.username}@${body.hostname}.local`
      : "SSH did not enable.";
    await refreshSshStatus();
  } catch (error) {
    sshResult.textContent = error.message;
  }
});

document.querySelector("#ssh-disable").addEventListener("click", async () => {
  try {
    await request("/api/system/ssh/disable", { method: "POST" });
    sshResult.textContent = "SSH disabled.";
    await refreshSshStatus();
  } catch (error) {
    sshResult.textContent = error.message;
  }
});

async function requestControllerPower(path, message, confirmation = null) {
  if (confirmation && !window.confirm(confirmation)) return;
  controllerPowerResult.textContent = message;
  try {
    const body = await request(path, { method: "POST" });
    controllerPowerResult.textContent = `${body.message}. This page may disconnect briefly.`;
  } catch (error) { controllerPowerResult.textContent = error.message; }
}

document.querySelector("#restart-usa-service").addEventListener("click", () => requestControllerPower(
  "/api/system/service/restart", "Scheduling service restart…",
));
document.querySelector("#reboot-controller").addEventListener("click", () => requestControllerPower(
  "/api/system/reboot", "Scheduling Raspberry Pi reboot…", "Reboot the Raspberry Pi now?",
));
document.querySelector("#shutdown-controller").addEventListener("click", () => requestControllerPower(
  "/api/system/shutdown", "Scheduling safe shutdown…", "Shut down the Raspberry Pi now? You will need to remove and restore power to start it again.",
));

function showOnboardingPhase(phase) {
  if(document.documentElement.dataset.setupWizard) return;
  onboardingNetworkStep.hidden = phase !== "network";
  onboardingDisclaimerStep.hidden = phase !== "disclaimer";
  if (phase === "pairing") {
    if (onboardingDialog.open) onboardingDialog.close();
    selectDashboardTab("setup");
    firstRunDiscovery.hidden = false;
    if (!firstRunDiscoveryStarted) {
      firstRunDiscoveryStarted = true;
      discoverSetupDevices();
    }
  } else if (["network", "disclaimer"].includes(phase) && !onboardingDialog.open) {
    onboardingDialog.showModal();
  } else if (phase === "complete" && onboardingDialog.open) {
    onboardingDialog.close();
  }
}

function renderWifiNetworks(select, networks) {
  select.replaceChildren(new Option("Choose a network", ""));
  networks.forEach((network) => select.append(
    new Option(`${network.ssid}${network.signal ? ` · ${network.signal}%` : ""}`, network.ssid),
  ));
  if (!networks.length) select.append(new Option("No cached networks — refresh the list", "", true, false));
}

function showControllerLink(result, prefix, suffix = "") {
  const link = document.createElement("a");
  link.href = "http://usa-controller:8787";
  link.textContent = "Open usa-controller:8787";
  result.replaceChildren(
    document.createTextNode(`${prefix} `),
    link,
    document.createTextNode(suffix ? ` ${suffix}` : ""),
  );
}

async function loadWifiNetworks() {
  const scan = await request("/api/onboarding/wifi");
  renderWifiNetworks(onboardingWifiSelect, scan.networks);
  renderWifiNetworks(setupWifiSelect, scan.networks);
  return scan.networks;
}

function wifiSignalLabel(percent) {
  if (!Number.isFinite(percent)) return "connected";
  if (percent >= 75) return "Excellent";
  if (percent >= 50) return "Good";
  if (percent >= 30) return "Fair";
  return "Weak";
}

async function refreshWifiStatus() {
  try {
    const body = await request("/api/system/wifi");
    const transport = body.transport || "offline";
    const internet = body.internet === true;
    wifiModeStatus.textContent = body.mode === "hotspot" ? "USA hotspot" : "home network";

    if (headerNetworkLabel) {
      headerNetworkLabel.textContent = transport === "ethernet"
        ? "ETHERNET"
        : transport === "wifi"
          ? "WIFI"
          : "NETWORK";
    }

    const signal = Number(body.signal_percent);
    const hasSignal = body.signal_percent != null && Number.isFinite(signal);
    const label = wifiSignalLabel(signal);

    if (wifiSummary) {
      if (transport === "ethernet") {
        wifiSummary.textContent = internet
          ? "Ethernet connected · Internet available"
          : "Ethernet connected · No Internet";
      } else if (body.mode === "hotspot" && transport === "offline") {
        wifiSummary.textContent = "Setup hotspot active";
      } else if (hasSignal) {
        wifiSummary.textContent = `${body.ssid || "Home WiFi"} · ${signal}% · ${label}${internet ? "" : " · No Internet"}`;
      } else if (transport === "wifi") {
        wifiSummary.textContent = internet
          ? "Connected to home WiFi"
          : "WiFi connected · No Internet";
      } else {
        wifiSummary.textContent = "No active network route";
      }
    }

    if (headerWifiStatus) {
      if (transport === "ethernet") {
        headerWifiStatus.textContent = internet ? "connected" : "No Internet";
      } else if (transport === "wifi") {
        headerWifiStatus.textContent = internet
          ? (hasSignal ? `${signal}% ${label}` : "connected")
          : "No Internet";
      } else if (body.mode === "hotspot") {
        headerWifiStatus.textContent = "hotspot";
      } else {
        headerWifiStatus.textContent = "offline";
      }
    }

    if (transport === "offline" && body.mode !== "hotspot") {
      setStatusLight(wifiStatusLight, "error");
    } else if (transport === "wifi" && hasSignal && signal < 30) {
      setStatusLight(wifiStatusLight, "error");
    } else if (body.mode === "hotspot" || (transport === "wifi" && hasSignal && signal < 50)) {
      setStatusLight(wifiStatusLight, "caution");
    } else {
      setStatusLight(wifiStatusLight, "ok");
    }

    if (wifiStatusLight) {
      const description = `${headerNetworkLabel?.textContent || "Network"}: ${transport === "wifi" && hasSignal ? signal + "% " + label : headerWifiStatus?.textContent || "checking"}${internet ? "" : " · No Internet"}`;
      wifiStatusLight.title = description;
      wifiStatusLight.setAttribute("aria-label", description + ". Open Wi-Fi settings");
    }
    if (wifiSettingsDetails && body.mode !== "hotspot" && !wifiSettingsDetails.dataset.userOpened) wifiSettingsDetails.open = false;
    if (body.last_result?.message) setupWifiResult.textContent = body.last_result.message;
  } catch {
    wifiModeStatus.textContent = "image only";
    if (headerNetworkLabel) headerNetworkLabel.textContent = "NETWORK";
    if (headerWifiStatus) headerWifiStatus.textContent = "unavailable";
    setStatusLight(wifiStatusLight, "error");
    if(wifiStatusLight){wifiStatusLight.title="Network unavailable";wifiStatusLight.setAttribute("aria-label","Network unavailable. Open Wi-Fi settings");}
  }
}
if(wifiStatusLight)wifiStatusLight.addEventListener("click",()=>{selectDashboardTab("setup");wifiSettingsDetails.open=true;wifiSettingsDetails.dataset.userOpened="true";wifiSettingsDetails.scrollIntoView({behavior:"smooth",block:"center"});});

[skellyConnectionsDetails, wifiSettingsDetails].filter(Boolean).forEach((details) => {
  details.addEventListener("toggle", () => { if (details.open) details.dataset.userOpened = "true"; });
});

async function refreshOnboarding() {
  const body = await request("/api/onboarding/status");
  if (!body.enabled) return;
  showOnboardingPhase(body.phase);
  if (body.phase === "network") {
    try {
      await loadWifiNetworks();
    } catch (error) {
      onboardingNetworkResult.textContent = error.message;
    }
  }
}

document.querySelector("#onboarding-stay-offline").addEventListener("click", async () => {
  onboardingNetworkResult.textContent = "Keeping the USA setup hotspot active…";
  try {
    const body = await request("/api/onboarding/offline", { method: "POST" });
    showOnboardingPhase(body.phase);
  } catch (error) { onboardingNetworkResult.textContent = error.message; }
});

document.querySelector("#onboarding-connect-wifi").addEventListener("click", async () => {
  const ssid = onboardingWifiManual.value.trim() || onboardingWifiSelect.value;
  if (!ssid) {
    onboardingNetworkResult.textContent = "Choose a WiFi network or enter a hidden network name.";
    return;
  }
  onboardingNetworkResult.textContent = "Saving WiFi and moving to your home network…";
  try {
    await request("/api/onboarding/wifi", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ ssid, password: onboardingWifiPassword.value }),
    });
    showControllerLink(
      onboardingNetworkResult,
      "WiFi saved. After this hotspot closes, join the same home network and",
      ".",
    );
  } catch (error) { onboardingNetworkResult.textContent = error.message; }
});

async function refreshWifiNetworks(result) {
  try {
    // Reading cached networks does not interrupt the hotspot. Get the board's
    // warning before submitting the request that actually starts a scan.
    const scan = await request("/api/onboarding/wifi");
    if (scan.rescan_warning && !window.confirm(scan.rescan_warning)) return;
    result.textContent = "Scheduling a fresh Wi-Fi scan…";
    const body = await request("/api/system/wifi/refresh", { method: "POST" });
    result.textContent = `${body.message}. If disconnected, reconnect to UltraSkellyAdvanced-Setup and reload this page.`;
  } catch (error) { result.textContent = error.message; }
}

document.querySelector("#onboarding-refresh-wifi").addEventListener("click", async () => {
  await refreshWifiNetworks(onboardingNetworkResult);
});

document.querySelector("#setup-wifi-connect").addEventListener("click", async () => {
  const ssid = setupWifiManual.value.trim() || setupWifiSelect.value;
  if (!ssid) {
    setupWifiResult.textContent = "Choose a nearby network or enter a hidden network name.";
    return;
  }
  setupWifiResult.textContent = "Saving WiFi. This page will disconnect while the controller changes networks…";
  try {
    await request("/api/onboarding/wifi", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ ssid, password: setupWifiPassword.value }),
    });
    showControllerLink(
      setupWifiResult,
      "WiFi saved. After joining the same home network,",
      ". If connection fails, the USA hotspot returns automatically.",
    );
  } catch (error) { setupWifiResult.textContent = error.message; }
});

document.querySelector("#setup-wifi-refresh").addEventListener("click", async () => {
  await refreshWifiNetworks(setupWifiResult);
});

document.querySelector("#setup-wifi-hotspot").addEventListener("click", async () => {
  setupWifiResult.textContent = "Returning to the USA setup hotspot…";
  try {
    await request("/api/system/wifi/hotspot", { method: "POST" });
    setupWifiResult.textContent = "Reconnect to UltraSkellyAdvanced-Setup, then open 192.168.4.1.";
  } catch (error) { setupWifiResult.textContent = error.message; }
});

onboardingAcceptCheck.addEventListener("change", () => {
  onboardingAccept.disabled = !onboardingAcceptCheck.checked;
});

onboardingAccept.addEventListener("click", async () => {
  try {
    const body = await request("/api/onboarding/disclaimer", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ accepted: true }),
    });
    showOnboardingPhase(body.phase);
  } catch (error) { onboardingDisclaimerResult.textContent = error.message; }
});

onboardingDialog.addEventListener("cancel", (event) => {
  event.preventDefault();
});

refreshStatus();
refreshAudioStatus().catch((error) => {
  speakerResult.textContent = `Speaker status unavailable: ${error.message}`;
});
refreshMediaStatus().catch((error) => {
  speakerVolumeResult.textContent = `Volume status unavailable: ${error.message}`;
});
refreshSensorStatus().catch((error) => {
  cameraResult.textContent = `Sensor status unavailable: ${error.message}`;
});
refreshPerceptionStatus().catch((error) => {
  perceptionResult.textContent = `Visitor monitor unavailable: ${error.message}`;
});
refreshBrainStatus().catch((error) => {
  brainResult.textContent = `Operator voice status unavailable: ${error.message}`;
});
refreshProviderStatus().catch((error) => {
  providerResult.textContent = `Provider setup unavailable: ${error.message}`;
});
refreshUpdateStatus().catch((error) => {
  updateResult.textContent = `Update status unavailable: ${error.message}`;
});
refreshOnboarding().catch(() => {});
refreshSshStatus().catch(() => {});
loadWifiNetworks().catch((error) => { setupWifiResult.textContent = error.message; });
refreshWifiStatus().catch(() => {});
window.setTimeout(() => refreshUpdateStatus(true).catch(() => {}), 60000);

window.USA.polling.start(
  "update-check",
  () => refreshUpdateStatus(true).catch(() => {}),
  86400000,
  { immediate: false }
);
window.USA.polling.start(
  "status",
  refreshStatus,
  5000,
  { immediate: false }
);

window.USA.polling.start(
  "audio-status",
  () => refreshAudioStatus().catch(() => {}),
  15000,
  { immediate: false }
);

schedulePerceptionPolling();

window.USA.polling.start(
  "brain",
  () => refreshBrainStatus().catch(() => {}),
  5000,
  { immediate: false }
);

window.USA.polling.start(
  "manual-camera",
  pollManualCamera,
  1800,
  { immediate: false }
);


if (audioOutputSelect) {
  audioOutputSelect.addEventListener("change", async () => {
    holdAudioOutputSelection(10000);
    renderAudioOutputControls();
    audioOutputResult.textContent = "Saving audio output…";
    try {
      const body = await saveOperationSettings();
      if (body?.settings) currentOperationSettings = body.settings;
      audioOutputResult.textContent = "Audio output saved.";
    } catch (error) {
      audioOutputResult.textContent = error.message;
    }
  });
}
if (jawFollowSpeech) {
  jawFollowSpeech.addEventListener("change", () => renderAudioOutputControls());
}
if (jawSyncOffset) {
  jawSyncOffset.addEventListener("input", () => {
    if (jawSyncOffsetValue) jawSyncOffsetValue.textContent = formatJawSyncOffset(jawSyncOffset.value);
  });
}
if (jawMirrorLevel) {
  jawMirrorLevel.addEventListener("input", () => {
    if (jawMirrorLevelValue) jawMirrorLevelValue.textContent = `${jawMirrorLevel.value}%`;
  });
}
if (saveAudioOutput) {
  saveAudioOutput.addEventListener("click", async () => {
    saveAudioOutput.disabled = true;
    audioOutputResult.textContent = "Saving audio output…";
    try {
      await saveOperationSettings();
      await refreshStatus();
      audioOutputResult.textContent = "Audio output saved.";
    } catch (error) {
      audioOutputResult.textContent = error.message;
    } finally {
      saveAudioOutput.disabled = false;
    }
  });
}
if (externalBluetoothDevice) {
  externalBluetoothDevice.addEventListener("change", () => {
    externalBluetoothPair.disabled = !externalBluetoothDevice.value;
  });
}
if (externalBluetoothScan) {
  externalBluetoothScan.addEventListener("click", async () => {
    externalBluetoothBusy = true;
    holdAudioOutputSelection(20000);
    externalBluetoothScan.disabled = true;
    externalBluetoothResult.textContent = "Scanning for Bluetooth devices…";
    try {
      const body = await request("/api/audio/external/scan", { method: "POST" });
      externalBluetoothDevice.replaceChildren();
      const placeholder = document.createElement("option");
      placeholder.value = "";
      placeholder.textContent = body.devices?.length ? "Choose a speaker" : "No Bluetooth devices found";
      externalBluetoothDevice.append(placeholder);
      (body.devices || []).forEach((device) => {
        const option = document.createElement("option");
        option.value = device.address;
        option.textContent = `${device.name} · ${device.address}${device.paired ? " · paired" : ""}`;
        externalBluetoothDevice.append(option);
      });
      externalBluetoothPair.disabled = true;
      externalBluetoothResult.textContent = body.devices?.length ? "Select your external speaker." : "No devices found. Put the speaker in pairing mode and scan again.";
    } catch (error) {
      externalBluetoothResult.textContent = error.message;
    } finally {
      externalBluetoothBusy = false;
      holdAudioOutputSelection(10000);
      externalBluetoothScan.disabled = false;
    }
  });
}
if (externalBluetoothPair) {
  externalBluetoothPair.addEventListener("click", async () => {
    if (!externalBluetoothDevice.value) return;
    externalBluetoothBusy = true;
    holdAudioOutputSelection(20000);
    externalBluetoothPair.disabled = true;
    externalBluetoothResult.textContent = "Pairing and connecting…";
    try {
      await request("/api/audio/external/select", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ address: externalBluetoothDevice.value }),
      });
      await refreshStatus();
      externalBluetoothResult.textContent = "External Bluetooth speaker connected and saved for auto-reconnect.";
    } catch (error) {
      externalBluetoothResult.textContent = error.message;
    } finally {
      externalBluetoothBusy = false;
      holdAudioOutputSelection(6000);
      externalBluetoothPair.disabled = !externalBluetoothDevice.value;
    }
  });
}
if (externalBluetoothReconnect) {
  externalBluetoothReconnect.addEventListener("click", async () => {
    externalBluetoothReconnect.disabled = true;
    externalBluetoothResult.textContent = "Reconnecting external speaker…";
    try {
      const body = await request("/api/audio/external/connect", { method: "POST" });
      await refreshStatus();
      externalBluetoothResult.textContent = `Connected to ${body.device_name || "external Bluetooth speaker"}.`;
    } catch (error) {
      externalBluetoothResult.textContent = error.message;
    } finally {
      externalBluetoothReconnect.disabled = false;
    }
  });
}
if (externalBluetoothForget) {
  externalBluetoothForget.addEventListener("click", async () => {
    externalBluetoothForget.disabled = true;
    externalBluetoothResult.textContent = "Removing saved external speaker…";
    try {
      await request("/api/audio/external/forget", { method: "POST" });
      if (audioOutputSelect) audioOutputSelect.value = "skelly";
      await refreshStatus();
      externalBluetoothResult.textContent = "External Bluetooth speaker forgotten.";
    } catch (error) {
      externalBluetoothResult.textContent = error.message;
    } finally {
      externalBluetoothForget.disabled = false;
    }
  });
}


// USA 0.28.0 PI MEDIA TTS UI — single-integration block
(() => {
  const $ = (id) => document.getElementById(id);
  const nameField = $('pi-tts-name');
  const textField = $('pi-tts-text');
  const generateButton = $('pi-tts-generate');
  const saveButton = $('pi-tts-save');
  const discardButton = $('pi-tts-discard');
  const audioPlayer = $('pi-tts-audio');
  const result = $('pi-tts-result');
  const providerLabel = $('pi-tts-provider');
  if (![nameField, textField, generateButton, saveButton,
        discardButton, audioPlayer, result, providerLabel].every(Boolean)) return;

  let previewId = null;
  let busy = false;
  const endpoint = '/api/pi-media/tts';
  const message = (value) => { result.textContent = value; };
  const buttons = () => {
    generateButton.disabled = busy;
    saveButton.disabled = busy || !previewId;
    discardButton.disabled = busy || !previewId;
  };
  let previewObjectUrl = null;
  const clearPreview = () => {
    if (previewObjectUrl) URL.revokeObjectURL(previewObjectUrl);
    previewObjectUrl = null;
    audioPlayer.pause();
    audioPlayer.removeAttribute('src');
    audioPlayer.load();
    audioPlayer.hidden = true;
    previewId = null;
    buttons();
  };
  const jsonRequest = async (url, options = {}) => {
    const response = await fetchWithOperatorAuth(url, {
      cache: 'no-store',
      credentials: 'same-origin',
      ...options,
      headers: { ...operatorAuthHeaders(), ...(options.body ? {'Content-Type': 'application/json'} : {}),
        ...(options.headers || {}) },
    });
    let data = {};
    try { data = await response.json(); } catch (_) { /* empty response */ }
    if (!response.ok) {
      throw new Error(typeof data.detail === 'string'
        ? data.detail : `Request failed (${response.status})`);
    }
    return data;
  };
  const discard = async () => {
    if (!previewId) return;
    const id = previewId;
    await jsonRequest(`${endpoint}/preview/${encodeURIComponent(id)}`, {
      method: 'DELETE',
    });
    clearPreview();
  };
  // The backend uses the current AI Provider Settings when Generate is pressed.
  providerLabel.textContent = 'Current AI Provider Settings';
  buttons();

  generateButton.addEventListener('click', async () => {
    if (busy) return;
    const dialogue = textField.value.trim();
    if (!dialogue) { message('Enter dialogue before generating speech.'); return; }
    if (dialogue.length > 600) { message('Dialogue exceeds 600 characters.'); return; }
    busy = true; buttons(); message('Generating audio…');
    try {
      // Avoid accumulating paid generated previews during repeated attempts.
      if (previewId) await discard();
      const data = await jsonRequest(`${endpoint}/generate`, {
        method: 'POST', body: JSON.stringify({text: dialogue}),
      });
      previewId = data.preview_id;
      providerLabel.textContent = data.provider || 'Configured voice';
      const previewResponse = await fetchWithOperatorAuth(`${endpoint}/preview/${encodeURIComponent(previewId)}`, {headers: operatorAuthHeaders(), cache: 'no-store'});
      if (!previewResponse.ok) throw new Error('Preview access failed. Sign in with the controller access password.');
      previewObjectUrl = URL.createObjectURL(await previewResponse.blob());
      audioPlayer.src = previewObjectUrl;
      audioPlayer.hidden = false;
      message('Generated. Preview in your browser, then Save or Discard.');
    } catch (error) {
      message(error.message || 'Unable to generate speech.');
    } finally { busy = false; buttons(); }
  });

  saveButton.addEventListener('click', async () => {
    if (busy || !previewId) return;
    const displayName = nameField.value.trim();
    if (!displayName || displayName.length > 120) {
      message('Enter a Media Name (1–120 characters).'); return;
    }
    // Filename is internal identity; friendly Media Name remains editable.
    const filename = `tts-${previewId}.wav`;
    busy = true; buttons(); message('Saving generated audio…');
    try {
      const status = await jsonRequest(`${endpoint}/save`, {
        method: 'POST',
        body: JSON.stringify({preview_id: previewId, filename,
          display_name: displayName}),
      });
      clearPreview();
      if (typeof renderPiMediaStatus === 'function') renderPiMediaStatus(status);
      message(`Saved “${displayName}” to Pi Media.`);
    } catch (error) {
      message(error.message || 'Save failed. Your preview is retained.');
    } finally { busy = false; buttons(); }
  });

  discardButton.addEventListener('click', async () => {
    if (busy || !previewId) return;
    busy = true; buttons();
    try { await discard(); message('Generated preview discarded.'); }
    catch (error) { message(error.message || 'Could not discard preview.'); }
    finally { busy = false; buttons(); }
  });
})();

// Backups are always encrypted; the password stays in memory only.
function backupHeaders() {
  return {"X-Backup-Password-Encoded": btoa(String.fromCharCode(...new TextEncoder().encode(document.querySelector("#backup-password").value))), ...operatorAuthHeaders()};
}
async function backupFile() {
  const file = document.querySelector("#settings-backup-file").files[0];
  if (!file || file.size > 128 * 1024 * 1024) throw new Error("Select an encrypted USA backup no larger than 128 MiB.");
  return file;
}
async function backupAction(action) {
  const response = await fetchWithOperatorAuth(`/api/backup/${action}`, {method: "POST", headers: {
    ...backupHeaders(), ...(action === "restore" ? {"X-Restore-Confirm": "replace"} : {})
  }, body: await backupFile()});
  const payload = await response.json();
  if (!response.ok) throw new Error(payload.detail || "Backup request failed");
  return payload;
}
document.querySelector("#backup-size").addEventListener("click", async () => {
  try {
    const payload = await request(`/api/backup/inventory?media=${document.querySelector("#backup-include-media").checked}&generated=${document.querySelector("#backup-include-generated").checked}`);
    document.querySelector("#backup-result").textContent = `${(payload.bytes / 1048576).toFixed(1)} MiB before compression; limit 128 MiB. ${payload.fits ? "Fits." : "Omit audio files to continue."}`;
  } catch (error) { document.querySelector("#backup-result").textContent = error.message; }
});
document.querySelector("#download-settings-backup").addEventListener("click", async (event) => {
  const button = event.currentTarget; button.disabled = true;
  const result = document.querySelector("#backup-result");
  try {
    const response = await fetchWithOperatorAuth(`/api/backup/download?media=${document.querySelector("#backup-include-media").checked}&generated=${document.querySelector("#backup-include-generated").checked}`, {method: "POST", headers: backupHeaders()});
    if (!response.ok) throw new Error((await response.json()).detail || "Backup failed");
    const url = URL.createObjectURL(await response.blob());
    const link = document.createElement("a"); link.href = url; link.download = "usa-backup.usabackup"; link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
    result.textContent = "Encrypted backup downloaded. Keep it and its password safe.";
  } catch (error) { result.textContent = error.message; }
  finally { button.disabled = false; }
});
let inspectedBackup = null;
for (const id of ["settings-backup-file", "backup-password"]) {
  document.getElementById(id).addEventListener("change", () => { inspectedBackup = null; document.querySelector("#restore-settings-backup").disabled = true; });
}
document.querySelector("#inspect-settings-backup").addEventListener("click", async () => {
  document.querySelector("#restore-settings-backup").disabled = true;
  try {
    const payload = await backupAction("inspect");
    inspectedBackup = await backupFile();
    document.querySelector("#backup-result").textContent = `${payload.message} Files: ${payload.files.join(", ")}. ${(payload.bytes / 1048576).toFixed(1)} MiB.`;
    document.querySelector("#restore-settings-backup").disabled = false;
  } catch (error) { document.querySelector("#backup-result").textContent = error.message; }
});
document.querySelector("#restore-settings-backup").addEventListener("click", async (event) => {
  if (!inspectedBackup || inspectedBackup !== await backupFile()) return;
  if (!window.confirm("Replace the files listed in Preview Restore? An encrypted recovery copy will be saved. Restart USA afterwards.")) return;
  const button = event.currentTarget; button.disabled = true;
  try {
    const payload = await backupAction("restore");
    document.querySelector("#backup-result").textContent = `${payload.message} Recovery copy: ${payload.recovery}`;
  } catch (error) { document.querySelector("#backup-result").textContent = error.message; }
});
document.querySelector("#verify-manual-update").addEventListener("click", async (event) => {
  const button = event.currentTarget;
  const result = document.querySelector("#manual-update-result");
  const install = document.querySelector("#install-manual-update");
  install.disabled = true; button.disabled = true;
  try {
    const file = document.querySelector("#manual-update-file").files[0];
    if (!file || file.size > 150 * 1024 * 1024) throw new Error("Select a release ZIP no larger than 150 MiB.");
    result.textContent = "Uploading and verifying…";
    const payload = await request("/api/update/manual/verify", {method: "POST", headers: {
      ...operatorAuthHeaders(), "Content-Type": "application/zip",
      "X-USA-Version": document.querySelector("#manual-update-version").value.trim(),
      "X-USA-SHA256": document.querySelector("#manual-update-sha256").value.trim(),
    }, body: file});
    install.dataset.token = payload.token;
    install.disabled = payload.installable === false; result.textContent = payload.message;
  } catch (error) { result.textContent = error.message; }
  finally { button.disabled = false; }
});
document.querySelector("#install-manual-update").addEventListener("click", async (event) => {
  const button = event.currentTarget;
  if (!window.confirm("Install the verified release and restart USA?")) return;
  button.disabled = true;
  try {
    const payload = await request("/api/update/manual/install", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({token: button.dataset.token})});
    document.querySelector("#manual-update-result").textContent = payload.message;
  } catch (error) { document.querySelector("#manual-update-result").textContent = error.message; }
});

document.querySelector("#operator-sign-in").addEventListener("click", async (event) => {
  const button = event.currentTarget;
  const username = document.querySelector("#operator-auth-user").value;
  const password = document.querySelector("#operator-auth-password").value;
  operatorAuthorization = `Basic ${btoa(String.fromCharCode(...new TextEncoder().encode(`${username}:${password}`)))}`;
  button.disabled = true;
  try {
    const response = await fetch("/api/backup/inventory", {headers: {"X-USA-Interactive-Auth": "1", ...operatorAuthHeaders()}});
    if (!response.ok) throw new Error("Sign-in failed. Check the username and controller access password.");
    document.querySelector("#operator-auth-password").value = "";
    const finish = finishOperatorLogin;
    operatorLoginPending = null; finishOperatorLogin = null;
    document.querySelector("#operator-auth-dialog").close();
    finish?.(true);
  } catch (error) { operatorAuthorization = ""; document.querySelector("#operator-auth-result").textContent = error.message; }
  finally { button.disabled = false; }
});
document.querySelector("#operator-auth-cancel").addEventListener("click", () => document.querySelector("#operator-auth-dialog").close());
document.querySelector("#operator-auth-dialog").addEventListener("close", () => {
  document.querySelector("#operator-auth-password").value = "";
  const finish = finishOperatorLogin;
  operatorLoginPending = null; finishOperatorLogin = null;
  finish?.(false);
});

document.querySelector("#list-backup-recoveries").addEventListener("click", async () => {
  const list = document.querySelector("#backup-recoveries"); list.replaceChildren();
  try {
    const payload = await request("/api/backup/recoveries");
    if (!payload.files.length) list.textContent = "No recovery copies yet.";
    for (const file of payload.files) {
      const button = document.createElement("button"); button.type = "button";
      button.textContent = `Download ${file.name} (${(file.bytes / 1024).toFixed(1)} KiB)`;
      button.addEventListener("click", async () => {
        try {
          const response = await fetchWithOperatorAuth(`/api/backup/recovery/${encodeURIComponent(file.name)}`, {headers: operatorAuthHeaders()});
          if (!response.ok) throw new Error("Recovery download failed");
          const url = URL.createObjectURL(await response.blob());
          const link = document.createElement("a"); link.href = url; link.download = file.name; link.click();
          setTimeout(() => URL.revokeObjectURL(url), 1000);
        } catch (error) { document.querySelector("#backup-result").textContent = error.message; }
      });
      list.append(button);
    }
  } catch (error) { list.textContent = error.message; }
});

for (const id of ["manual-update-file", "manual-update-version", "manual-update-sha256"]) {
  document.getElementById(id).addEventListener("change", () => {
    const install = document.querySelector("#install-manual-update");
    install.disabled = true; delete install.dataset.token;
  });
}

document.querySelector('#media-edit-jaw-timing').addEventListener('input',e=>{document.querySelector('#media-edit-jaw-timing-value').textContent=`${e.target.value} ms`;});
