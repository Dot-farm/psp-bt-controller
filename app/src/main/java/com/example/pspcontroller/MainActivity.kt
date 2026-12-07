package com.example.pspcontroller

import android.Manifest
import android.annotation.SuppressLint
import android.bluetooth.*
import android.content.Context
import android.content.Intent
import android.os.Build
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.graphics.Color
import android.view.Gravity
import android.view.MotionEvent
import android.view.View
import android.view.ViewGroup
import android.widget.Button
import android.widget.CheckBox
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.EditText
import android.widget.Toast
import android.widget.TextView
import androidx.appcompat.app.AppCompatActivity
import androidx.core.app.ActivityCompat
import com.journeyapps.barcodescanner.ScanContract
import com.journeyapps.barcodescanner.ScanOptions
import org.json.JSONObject
import java.net.DatagramPacket
import java.net.DatagramSocket
import java.net.InetAddress
import java.util.concurrent.Executors

@SuppressLint("MissingPermission")
class MainActivity : AppCompatActivity() {

    private var hidDevice: BluetoothHidDevice? = null
    private var hostDevice: BluetoothDevice? = null

    // Report state: 12 buttons plus two signed analog axes.
    private var buttonState: Int = 0
    private var analogX: Byte = 0
    private var analogY: Byte = 0

    // User-customisable on-screen control layout.
    private var isLayoutEditing = false
    private var selectedControl: View? = null
    private var lastDragRawX = 0f
    private var lastDragRawY = 0f
    private val layoutPrefs by lazy {
        getSharedPreferences("controller_layout", Context.MODE_PRIVATE)
    }
    private val customizableControlIds = intArrayOf(
        R.id.btnCross, R.id.btnCircle, R.id.btnSquare, R.id.btnTriangle,
        R.id.btnL, R.id.btnR, R.id.btnSelect, R.id.btnStart,
        R.id.btnUp, R.id.btnDown, R.id.btnLeft, R.id.btnRight,
        R.id.analogStick
    )

    // Optional Wi-Fi connection to the Windows companion app.
    private val pcExecutor = Executors.newSingleThreadExecutor()
    @Volatile private var pcConnected = false
    @Volatile private var pcAddress: InetAddress? = null
    @Volatile private var pcPin: String? = null
    private var pcSocket: DatagramSocket? = null // accessed only on pcExecutor
    private val pcPort = 26760
    private val pcHeartbeatHandler = Handler(Looper.getMainLooper())
    private val qrScanLauncher = registerForActivityResult(ScanContract()) { result ->
        result.contents?.let { handlePairingQr(it) }
    }

    private val pcHeartbeat = object : Runnable {
        override fun run() {
            if (pcConnected) {
                sendPcState()
                pcHeartbeatHandler.postDelayed(this, 500)
            }
        }
    }

    private val hidDescriptor = byteArrayOf(
        0x05.toByte(), 0x01.toByte(),
        0x09.toByte(), 0x05.toByte(),
        0xA1.toByte(), 0x01.toByte(),
        0x85.toByte(), 0x01.toByte(),
        0x05.toByte(), 0x09.toByte(),
        0x19.toByte(), 0x01.toByte(),
        0x29.toByte(), 0x0C.toByte(),
        0x15.toByte(), 0x00.toByte(),
        0x25.toByte(), 0x01.toByte(),
        0x75.toByte(), 0x01.toByte(),
        0x95.toByte(), 0x0C.toByte(),
        0x81.toByte(), 0x02.toByte(),
        0x75.toByte(), 0x04.toByte(),
        0x95.toByte(), 0x01.toByte(),
        0x81.toByte(), 0x03.toByte(),
        0x05.toByte(), 0x01.toByte(),
        0x09.toByte(), 0x30.toByte(),
        0x09.toByte(), 0x31.toByte(),
        0x15.toByte(), 0x81.toByte(),
        0x25.toByte(), 0x7F.toByte(),
        0x75.toByte(), 0x08.toByte(),
        0x95.toByte(), 0x02.toByte(),
        0x81.toByte(), 0x02.toByte(),
        0xC0.toByte()
    )

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        requestBluetoothPermissions()
        showConnectionScreen()
    }

    private fun showConnectionScreen() {
        setContentView(R.layout.activity_connection)
        findViewById<Button>(R.id.btnScanPc).setOnClickListener {
            val options = ScanOptions().apply {
                setDesiredBarcodeFormats(ScanOptions.QR_CODE)
                setPrompt("Scan the QR code shown on Windows Companion")
                setBeepEnabled(false)
                setOrientationLocked(false)
            }
            qrScanLauncher.launch(options)
        }
        findViewById<Button>(R.id.btnConnectPc).setOnClickListener { connectPc() }
        findViewById<Button>(R.id.btnBluetoothMode).setOnClickListener {
            initBluetoothHid()
            val discoverableIntent = Intent(BluetoothAdapter.ACTION_REQUEST_DISCOVERABLE).apply {
                putExtra(BluetoothAdapter.EXTRA_DISCOVERABLE_DURATION, 300)
            }
            startActivity(discoverableIntent)
        }
    }

    private fun showControllerScreen() {
        setContentView(R.layout.activity_main)
        disableChildClipping(findViewById(android.R.id.content))
        findViewById<View>(R.id.connectionPanel).visibility = View.GONE
        setupButtons()
        setupLayoutEditor()
        restoreControlLayout()
    }

    private fun openSettingsScreen() {
        isLayoutEditing = false
        val scroll = ScrollView(this).apply {
            setBackgroundColor(Color.rgb(8, 15, 29))
            isFillViewport = true
        }
        val page = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(22, 20, 22, 24)
        }
        scroll.addView(page)
        page.addView(Button(this).apply {
            text = "‹  BACK TO CONTROLLER"
            setTextColor(Color.WHITE)
            setBackgroundColor(Color.rgb(25, 45, 70))
            setOnClickListener { showControllerScreen() }
        }, LinearLayout.LayoutParams(-1, 52))
        page.addView(TextView(this).apply {
            text = "Controller settings"
            textSize = 25f
            setTextColor(Color.WHITE)
            setPadding(0, 22, 0, 4)
        })
        page.addView(TextView(this).apply {
            text = "Move, resize, or hide the controls you do not use."
            textSize = 14f
            setTextColor(Color.rgb(160, 179, 205))
            setPadding(0, 0, 0, 18)
        })
        page.addView(Button(this).apply {
            text = "ARRANGE POSITIONS ON GAMEPAD"
            setTextColor(Color.rgb(5, 18, 34))
            setBackgroundColor(Color.rgb(48, 202, 229))
            setOnClickListener {
                showControllerScreen()
                isLayoutEditing = true
                selectedControl = null
                findViewById<Button>(R.id.btnEditLayout).visibility = View.GONE
                findViewById<View>(R.id.layoutEditorPanel).visibility = View.VISIBLE
                updateSelectedControlLabel()
            }
        }, LinearLayout.LayoutParams(-1, 54).apply { bottomMargin = 16 })
        page.addView(Button(this).apply {
            text = "RESET ALL CONTROLS"
            setTextColor(Color.WHITE)
            setBackgroundColor(Color.rgb(36, 51, 73))
            setOnClickListener { resetControlLayout(); openSettingsScreen() }
        }, LinearLayout.LayoutParams(-1, 48).apply { bottomMargin = 16 })
        page.addView(TextView(this).apply {
            text = "VISIBLE BUTTONS"
            textSize = 12f
            setTextColor(Color.rgb(48, 202, 229))
        })
        val controls = listOf(
            R.id.btnCross to "Cross (X)", R.id.btnCircle to "Circle (O)",
            R.id.btnTriangle to "Triangle", R.id.btnSquare to "Square",
            R.id.btnUp to "D-pad up", R.id.btnDown to "D-pad down",
            R.id.btnLeft to "D-pad left", R.id.btnRight to "D-pad right",
            R.id.analogStick to "Analog stick", R.id.btnL to "L shoulder",
            R.id.btnR to "R shoulder", R.id.btnSelect to "Select", R.id.btnStart to "Start"
        )
        controls.forEach { pair ->
            val id = pair.first
            val label = pair.second
            val row = LinearLayout(this).apply {
                orientation = LinearLayout.HORIZONTAL
                gravity = Gravity.CENTER_VERTICAL
                setPadding(12, 4, 8, 4)
                setBackgroundColor(Color.rgb(17, 29, 47))
            }
            row.addView(CheckBox(this).apply {
                text = label
                textSize = 14f
                setTextColor(Color.WHITE)
                isChecked = layoutPrefs.getBoolean(id.toString() + "_visible", true)
                setOnCheckedChangeListener { _, checked ->
                    layoutPrefs.edit().putBoolean(id.toString() + "_visible", checked).apply()
                }
            }, LinearLayout.LayoutParams(0, 48, 1f))
            row.addView(Button(this).apply {
                text = "−"
                setTextColor(Color.WHITE)
                setBackgroundColor(Color.rgb(37, 57, 83))
                setOnClickListener { changeStoredScale(id, -0.1f) }
            }, LinearLayout.LayoutParams(44, 42))
            row.addView(Button(this).apply {
                text = "+"
                setTextColor(Color.WHITE)
                setBackgroundColor(Color.rgb(37, 57, 83))
                setOnClickListener { changeStoredScale(id, 0.1f) }
            }, LinearLayout.LayoutParams(44, 42))
            page.addView(row, LinearLayout.LayoutParams(-1, 58).apply { bottomMargin = 5 })
        }
        page.addView(Button(this).apply {
            text = "DISCONNECT FROM WINDOWS PC"
            setTextColor(Color.WHITE)
            setBackgroundColor(Color.rgb(125, 43, 58))
            setOnClickListener { disconnectPc() }
        }, LinearLayout.LayoutParams(-1, 50).apply { topMargin = 20 })
        setContentView(scroll)
    }

    private fun changeStoredScale(viewId: Int, change: Float) {
        val key = viewId.toString() + "_scale"
        val current = layoutPrefs.getFloat(key, 1f)
        layoutPrefs.edit().putFloat(key, (current + change).coerceIn(0.6f, 1.8f)).apply()
    }

    private fun requestBluetoothPermissions() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
            ActivityCompat.requestPermissions(
                this,
                arrayOf(
                    Manifest.permission.BLUETOOTH_CONNECT,
                    Manifest.permission.BLUETOOTH_ADVERTISE,
                    Manifest.permission.BLUETOOTH_SCAN
                ),
                101
            )
        }
    }

    private fun initBluetoothHid() {
        val btManager = getSystemService(Context.BLUETOOTH_SERVICE) as BluetoothManager
        val btAdapter = btManager.adapter

        btAdapter.getProfileProxy(this, object : BluetoothProfile.ServiceListener {
            override fun onServiceConnected(profile: Int, proxy: BluetoothProfile) {
                if (profile == BluetoothProfile.HID_DEVICE) {
                    hidDevice = proxy as BluetoothHidDevice
                    val sdp = BluetoothHidDeviceAppSdpSettings(
                        "PSP Virtual Gamepad",
                        "Bluetooth HID Controller",
                        "Custom",
                        BluetoothHidDevice.SUBCLASS1_COMBO,
                        hidDescriptor
                    )
                    hidDevice?.registerApp(
                        sdp, null, null, Executors.newSingleThreadExecutor(), hidCallback
                    )
                }
            }

            override fun onServiceDisconnected(profile: Int) {
                hidDevice = null
            }
        }, BluetoothProfile.HID_DEVICE)
    }

    private val hidCallback = object : BluetoothHidDevice.Callback() {
        override fun onAppStatusChanged(pluggedDevice: BluetoothDevice?, registered: Boolean) {
            runOnUiThread {
                if (registered) {
                    Toast.makeText(
                        this@MainActivity,
                        "Bluetooth gamepad ready to pair",
                        Toast.LENGTH_SHORT
                    ).show()
                }
            }
        }

        override fun onConnectionStateChanged(device: BluetoothDevice, state: Int) {
            runOnUiThread {
                if (state == BluetoothProfile.STATE_CONNECTED) {
                    hostDevice = device
                    showControllerScreen()
                    Toast.makeText(
                        this@MainActivity,
                        "Connected to ${device.name}",
                        Toast.LENGTH_SHORT
                    ).show()
                    sendHidReport()
                } else if (state == BluetoothProfile.STATE_DISCONNECTED) {
                    hostDevice = null
                    Toast.makeText(this@MainActivity, "Bluetooth disconnected", Toast.LENGTH_SHORT).show()
                }
            }
        }
    }

    private fun setupButtons() {
        bindButton(R.id.btnCross, 0)
        bindButton(R.id.btnCircle, 1)
        bindButton(R.id.btnSquare, 2)
        bindButton(R.id.btnTriangle, 3)
        bindButton(R.id.btnL, 4)
        bindButton(R.id.btnR, 5)
        bindButton(R.id.btnSelect, 6)
        bindButton(R.id.btnStart, 7)
        bindButton(R.id.btnUp, 8)
        bindButton(R.id.btnDown, 9)
        bindButton(R.id.btnLeft, 10)
        bindButton(R.id.btnRight, 11)

        val analog = findViewById<AnalogStickView>(R.id.analogStick)
        analog.onMoveListener = { x, y ->
            analogX = x
            analogY = y
            sendHidReport()
            sendPcState()
        }
        analog.setOnTouchListener { view, event ->
            if (isLayoutEditing) {
                handleLayoutTouch(view, event)
                true
            } else {
                false
            }
        }
    }

    private fun bindButton(viewId: Int, bitIndex: Int) {
        var activePointerId = MotionEvent.INVALID_POINTER_ID
        findViewById<View>(viewId).setOnTouchListener { view, event ->
            if (isLayoutEditing) {
                handleLayoutTouch(view, event)
                true
            } else {
                when (event.actionMasked) {
                    MotionEvent.ACTION_DOWN -> {
                        activePointerId = event.getPointerId(event.actionIndex)
                        view.isPressed = true
                        buttonState = buttonState or (1 shl bitIndex)
                        sendHidReport()
                        sendPcState()
                    }
                    MotionEvent.ACTION_POINTER_DOWN -> {
                        if (activePointerId == MotionEvent.INVALID_POINTER_ID) {
                            activePointerId = event.getPointerId(event.actionIndex)
                            view.isPressed = true
                            buttonState = buttonState or (1 shl bitIndex)
                            sendHidReport()
                            sendPcState()
                        }
                    }
                    MotionEvent.ACTION_POINTER_UP -> {
                        if (event.getPointerId(event.actionIndex) == activePointerId) {
                            activePointerId = MotionEvent.INVALID_POINTER_ID
                            view.isPressed = false
                            buttonState = buttonState and (1 shl bitIndex).inv()
                            sendHidReport()
                            sendPcState()
                        }
                    }
                    MotionEvent.ACTION_UP, MotionEvent.ACTION_CANCEL -> {
                        activePointerId = MotionEvent.INVALID_POINTER_ID
                        view.isPressed = false
                        buttonState = buttonState and (1 shl bitIndex).inv()
                        sendHidReport()
                        sendPcState()
                    }
                }
                true
            }
        }
    }

    private fun disableChildClipping(group: ViewGroup) {
        group.clipChildren = false
        group.clipToPadding = false
        for (index in 0 until group.childCount) {
            val child = group.getChildAt(index)
            if (child is ViewGroup) disableChildClipping(child)
        }
    }

    private fun setupLayoutEditor() {
        findViewById<Button>(R.id.btnEditLayout).apply {
            text = "SETTINGS"
            setOnClickListener { openSettingsScreen() }
        }

        findViewById<Button>(R.id.btnDoneLayout).setOnClickListener {
            isLayoutEditing = false
            selectedControl = null
            openSettingsScreen()
        }

        findViewById<Button>(R.id.btnSizeDown).setOnClickListener {
            resizeSelectedControl(-0.1f)
        }
        findViewById<Button>(R.id.btnSizeUp).setOnClickListener {
            resizeSelectedControl(0.1f)
        }
        findViewById<Button>(R.id.btnResetLayout).setOnClickListener {
            resetControlLayout()
        }
    }

    private fun handleLayoutTouch(view: View, event: MotionEvent) {
        when (event.actionMasked) {
            MotionEvent.ACTION_DOWN -> {
                selectedControl = view
                lastDragRawX = event.rawX
                lastDragRawY = event.rawY
                updateSelectedControlLabel()
            }
            MotionEvent.ACTION_MOVE -> {
                val dx = event.rawX - lastDragRawX
                val dy = event.rawY - lastDragRawY
                view.translationX += dx
                view.translationY += dy
                lastDragRawX = event.rawX
                lastDragRawY = event.rawY
            }
            MotionEvent.ACTION_UP, MotionEvent.ACTION_CANCEL -> {
                saveControlLayout(view)
                view.performClick()
            }
        }
    }

    private fun resizeSelectedControl(change: Float) {
        val view = selectedControl ?: run {
            Toast.makeText(this, "Tap a control first", Toast.LENGTH_SHORT).show()
            return
        }
        val newScale = (view.scaleX + change).coerceIn(0.6f, 1.8f)
        view.scaleX = newScale
        view.scaleY = newScale
        saveControlLayout(view)
    }

    private fun saveControlLayout(view: View) {
        layoutPrefs.edit()
            .putFloat("${view.id}_x", view.translationX)
            .putFloat("${view.id}_y", view.translationY)
            .putFloat("${view.id}_scale", view.scaleX)
            .apply()
    }

    private fun restoreControlLayout() {
        customizableControlIds.forEach { id ->
            val view = findViewById<View>(id)
            view.translationX = layoutPrefs.getFloat("${id}_x", 0f)
            view.translationY = layoutPrefs.getFloat("${id}_y", 0f)
            val scale = layoutPrefs.getFloat("${id}_scale", 1f).coerceIn(0.6f, 1.8f)
            view.scaleX = scale
            view.scaleY = scale
            view.visibility = if (layoutPrefs.getBoolean(id.toString() + "_visible", true)) View.VISIBLE else View.GONE
        }
    }

    private fun resetControlLayout() {
        layoutPrefs.edit().clear().apply()
        customizableControlIds.forEach { id ->
            val control = findViewById<View>(id)
            if (control != null) {
                control.translationX = 0f
                control.translationY = 0f
                control.scaleX = 1f
                control.scaleY = 1f
                control.visibility = View.VISIBLE
            }
        }
        selectedControl = null
        Toast.makeText(this, "Controller layout restored to default", Toast.LENGTH_SHORT).show()
    }

    private fun updateSelectedControlLabel() {
        val label = selectedControl?.let { view ->
            when (view.id) {
                R.id.analogStick -> "ANALOG"
                R.id.btnCross -> "CROSS"
                R.id.btnCircle -> "CIRCLE"
                R.id.btnSquare -> "SQUARE"
                R.id.btnTriangle -> "TRIANGLE"
                R.id.btnL -> "L"
                R.id.btnR -> "R"
                R.id.btnSelect -> "SELECT"
                R.id.btnStart -> "START"
                R.id.btnUp -> "D-PAD UP"
                R.id.btnDown -> "D-PAD DOWN"
                R.id.btnLeft -> "D-PAD LEFT"
                R.id.btnRight -> "D-PAD RIGHT"
                else -> "CONTROL"
            }
        } ?: "Select a control"
        findViewById<TextView>(R.id.textSelectedControl).text = label
    }

    private fun sendHidReport() {
        val device = hostDevice ?: return
        val report = byteArrayOf(
            (buttonState and 0xFF).toByte(),
            ((buttonState shr 8) and 0xFF).toByte(),
            analogX,
            analogY
        )
        hidDevice?.sendReport(device, 1, report)
    }

    private fun handlePairingQr(contents: String) {
        try {
            val payload = JSONObject(contents)
            if (payload.optString("type") != "psp-bt-gamepad" || payload.optInt("version") != 1) {
                throw IllegalArgumentException("This QR code is not for PSP BT Gamepad")
            }

            val host = payload.getString("host").trim()
            val port = payload.optInt("port", pcPort)
            val token = payload.getString("token")
            val expiresAt = payload.optLong("expires_at", 0L)
            val now = System.currentTimeMillis() / 1000L

            if (port != pcPort) throw IllegalArgumentException("Unsupported companion port")
            if (expiresAt <= now || expiresAt > now + 3600L) {
                throw IllegalArgumentException("This QR code has expired. Create a new one on Windows.")
            }
            if (!token.matches(Regex("^[A-Za-z0-9_-]{40,60}$"))) {
                throw IllegalArgumentException("The QR code contains an invalid session token")
            }

            val address = InetAddress.getByName(host)
            if (address !is java.net.Inet4Address || address.isAnyLocalAddress || address.isMulticastAddress) {
                throw IllegalArgumentException("The QR code does not contain a valid PC IPv4 address")
            }

            findViewById<EditText>(R.id.inputPcIp).setText(host)
            findViewById<EditText>(R.id.inputPcPin).setText(token)
            connectPc()
        } catch (error: Exception) {
            Toast.makeText(
                this,
                error.message ?: "Could not read this pairing QR code",
                Toast.LENGTH_LONG
            ).show()
        }
    }

    private fun connectPc() {
        val ipText = findViewById<EditText>(R.id.inputPcIp).text.toString().trim()
        if (ipText.isEmpty()) {
            Toast.makeText(this, "Enter your laptop's local IPv4 address", Toast.LENGTH_SHORT).show()
            return
        }

        val pin = findViewById<EditText>(R.id.inputPcPin).text.toString().trim()
        val legacyPin = pin.length == 6 && pin.all { it.isDigit() }
        val sessionToken = pin.matches(Regex("^[A-Za-z0-9_-]{40,60}$"))
        if (!legacyPin && !sessionToken) {
            Toast.makeText(this, "Scan the Windows QR code or enter a valid pairing credential", Toast.LENGTH_SHORT).show()
            return
        }

        val address = try {
            InetAddress.getByName(ipText)
        } catch (_: Exception) {
            Toast.makeText(this, "That IP address is not valid", Toast.LENGTH_SHORT).show()
            return
        }

        pcAddress = address
        pcPin = pin
        pcConnected = false
        pcExecutor.execute {
            try {
                if (pcSocket == null || pcSocket?.isClosed == true) pcSocket = DatagramSocket()
                pcSocket?.soTimeout = 3000
                sendPcPacket(
                    JSONObject()
                        .put("type", "hello")
                        .put("app", "PSP BT Gamepad")
                        .put("pin", pin)
                        .put("token", pin)
                        .toString(),
                    address
                )
                val buffer = ByteArray(1024)
                val response = DatagramPacket(buffer, buffer.size)
                pcSocket?.receive(response)
                if (response.address != address || response.port != pcPort) {
                    throw IllegalStateException("Received a response from an unexpected device")
                }
                val acknowledgement = JSONObject(String(response.data, 0, response.length, Charsets.UTF_8))
                if (acknowledgement.optString("type") != "hello_ack") {
                    throw IllegalStateException("Windows companion did not confirm the connection")
                }
                pcSocket?.soTimeout = 0
                pcConnected = true
                runOnUiThread {
                    pcHeartbeatHandler.removeCallbacks(pcHeartbeat)
                    pcHeartbeatHandler.postDelayed(pcHeartbeat, 500)
                    showControllerScreen()
                    Toast.makeText(this@MainActivity, "Connected to Windows companion", Toast.LENGTH_SHORT).show()
                }
            } catch (error: Exception) {
                pcConnected = false
                pcSocket?.close()
                pcSocket = null
                runOnUiThread {
                    Toast.makeText(
                        this@MainActivity,
                        "Connection failed: no response from the Windows companion.",
                        Toast.LENGTH_LONG
                    ).show()
                }
            }
        }
        Toast.makeText(this, "Connecting to $ipText:$pcPort…", Toast.LENGTH_SHORT).show()
    }

    private fun disconnectPc() {
        pcConnected = false
        pcHeartbeatHandler.removeCallbacks(pcHeartbeat)
        val address = pcAddress
        val pin = pcPin
        pcAddress = null
        pcPin = null
        pcExecutor.execute {
            try {
                if (address != null && pin != null && pcSocket != null && pcSocket?.isClosed == false) {
                    sendPcPacket(
                        JSONObject()
                            .put("type", "state")
                            .put("buttons", 0)
                            .put("x", 0)
                            .put("y", 0)
                            .put("pin", pin)
                        .put("token", pin)
                            .toString(),
                        address
                    )
                }
            } catch (_: Exception) {
                // Closing the socket below still releases the local connection.
            } finally {
                pcSocket?.close()
                pcSocket = null
            }
        }
        pcConnected = false
        showConnectionScreen()
        Toast.makeText(this, "PC connection stopped", Toast.LENGTH_SHORT).show()
    }

    private fun sendPcState() {
        if (!pcConnected) return
        val address = pcAddress ?: return
        val pin = pcPin ?: return
        val packet = JSONObject()
            .put("type", "state")
            .put("buttons", buttonState)
            .put("x", analogX.toInt())
            .put("y", analogY.toInt())
            .put("pin", pin)
                        .put("token", pin)
            .toString()

        pcExecutor.execute {
            try {
                if (pcSocket == null || pcSocket?.isClosed == true) {
                    pcSocket = DatagramSocket()
                }
                sendPcPacket(packet, address)
            } catch (error: Exception) {
                pcConnected = false
                pcHeartbeatHandler.removeCallbacks(pcHeartbeat)
                runOnUiThread {
                    showConnectionScreen()
                    Toast.makeText(
                        this@MainActivity,
                        "PC send failed: ${error.message}",
                        Toast.LENGTH_LONG
                    ).show()
                }
            }
        }
    }

    private fun sendPcPacket(message: String, address: InetAddress) {
        val bytes = message.toByteArray(Charsets.UTF_8)
        val packet = DatagramPacket(bytes, bytes.size, address, pcPort)
        pcSocket?.send(packet)
    }

    override fun onDestroy() {
        pcConnected = false
        pcHeartbeatHandler.removeCallbacks(pcHeartbeat)
        pcExecutor.execute {
            pcSocket?.close()
            pcSocket = null
        }
        pcExecutor.shutdown()
        super.onDestroy()
    }
}
