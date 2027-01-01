package lv.armalv.planetseedhunter

import android.app.Activity
import android.content.Context
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.os.Bundle
import android.view.Gravity
import android.view.View
import android.widget.Button
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import java.security.MessageDigest
import kotlin.math.max
import kotlin.math.roundToInt
import kotlin.random.Random

// Planet Seed Hunter for Android — built by Mary and her little sister Arcia.
// Luck to authorship: roll a seed, judge the planet, keep the favourites.

data class Planet(
    val seed: String, val name: String, val size: String, val composition: String,
    val sun: String, val moons: Int, val rings: Boolean, val life: Boolean,
    val anomaly: String?, val palette: Int, val oneIn: Int, val tier: String,
    val reasons: List<String>
) {
    fun line(): String =
        "$name · $tier · 1 in $oneIn\n$size $composition · $sun sun · $moons moon(s)" +
        (if (rings) " · ringed" else "") + (if (life) " · life" else "") +
        (if (anomaly != null) " · $anomaly" else "") + "\nseed: $seed"
}

object Generator {
    private val sizes = listOf("dwarf" to 0.30, "terrestrial" to 0.50, "giant" to 0.20)
    private val comps = listOf("solid" to 0.35, "liquid" to 0.25, "mixed" to 0.25)
    private val suns = listOf(
        "white" to 0.30, "yellow" to 0.30, "orange" to 0.18, "red" to 0.12, "blue" to 0.10)
    private val anomalies = listOf("monochrome", "glitching", "split", "hollow",
        "mirrored", "transparent-ocean", "crystalline", "patchwork")
    private val nameA = listOf("Ara", "Vel", "Mor", "Syl", "Kae", "Nor", "Ilya", "Ren", "Tal", "Ond", "Mira", "Sol")
    private val nameB = listOf("une", "aris", "ova", "eth", "ira", "on", "aya", "is", "ora", "ek", "ia")

    private fun rng(seed: String): Random {
        val d = MessageDigest.getInstance("SHA-256")
            .digest("planet-seed-hunter:$seed".toByteArray())
        var v = 0L
        for (i in 0 until 8) v = (v shl 8) or (d[i].toLong() and 0xFF)
        return Random(v)
    }

    private fun weighted(r: Random, table: List<Pair<String, Double>>): Pair<String, Double> {
        val roll = r.nextDouble(); var acc = 0.0
        for (item in table) { acc += item.second; if (roll < acc) return item }
        return table.last()
    }

    private fun tier(oneIn: Int): String = when {
        oneIn >= 2000 -> "mythic"; oneIn >= 450 -> "legendary"; oneIn >= 100 -> "epic"
        oneIn >= 25 -> "rare"; oneIn >= 6 -> "uncommon"; else -> "common"
    }

    fun generate(seed: String): Planet {
        val r = rng(seed)
        val (size, sizeP) = weighted(r, sizes)
        val composition: String; val compP: Double
        if (size == "giant") {
            if (r.nextDouble() < 0.85) { composition = "gas"; compP = 0.85 }
            else { composition = "mixed"; compP = 0.15 }
        } else {
            val c = weighted(r, comps); composition = c.first; compP = c.second / 0.85
        }
        val (sun, sunP) = weighted(r, suns)
        val moons: Int; val moonP: Double
        when (size) {
            "dwarf" -> { moons = 0; moonP = 1.0 }
            "terrestrial" -> {
                val w = listOf(0.25, 0.45, 0.22, 0.08); var roll = r.nextDouble(); var m = 3
                for (i in w.indices) { if (roll < w[i]) { m = i; break }; roll -= w[i] }
                moons = m; moonP = w[m]
            }
            else -> {
                val w = listOf(0.15, 0.25, 0.25, 0.18, 0.11, 0.06); var roll = r.nextDouble(); var m = 6
                for (i in w.indices) { if (roll < w[i]) { m = i + 1; break }; roll -= w[i] }
                moons = m; moonP = w[m - 1]
            }
        }
        val rings = size == "giant" && r.nextDouble() < 0.45
        val ringP = if (size == "giant") (if (rings) 0.45 else 0.55) else 1.0
        val life = r.nextDouble() < 0.004 && (composition == "liquid" || composition == "mixed")
        val lifeP = if (life) 0.004 else 1.0
        val anomaly = if (r.nextDouble() < 0.005) anomalies[r.nextInt(anomalies.size)] else null
        val anomalyP = if (anomaly != null) 0.005 / anomalies.size else 1.0
        val palette = r.nextInt(Palettes.all.size)
        val name = nameA[r.nextInt(nameA.size)] + nameB[r.nextInt(nameB.size)]

        val parts = listOf(
            sizeP to "$size size", compP to "$composition composition", sunP to "$sun sun",
            moonP to "$moons moon(s)", ringP to if (rings) "ringed giant" else "",
            lifeP to if (life) "life-bearing" else "",
            anomalyP to if (anomaly != null) "$anomaly anomaly" else "")
        val probability = parts.fold(1.0) { a, p -> a * p.first }
        val oneIn = max(1, (1.0 / probability).roundToInt())
        var reasons = parts.filter { it.second.isNotEmpty() && it.first < 0.50 }
            .sortedBy { it.first }.map { it.second }
        if (life) reasons = listOf("life-bearing") + reasons.filter { it != "life-bearing" }
        if (anomaly != null) reasons = listOf("$anomaly anomaly") + reasons.filter { "anomaly" !in it }
        return Planet(seed, name, size, composition, sun, moons, rings, life,
            anomaly, palette, oneIn, tier(oneIn), reasons.take(3))
    }

    val contracts: List<Pair<String, (Planet) -> Boolean>> = listOf(
        "Ringed giant" to { p: Planet -> p.size == "giant" && p.rings },
        "Ocean world" to { p: Planet -> p.composition == "liquid" },
        "Red-sun terrestrial" to { p: Planet -> p.size == "terrestrial" && p.sun == "red" },
        "Many moons" to { p: Planet -> p.moons >= 4 },
        "Living world" to { p: Planet -> p.life },
        "Anomaly hunter" to { p: Planet -> p.anomaly != null },
        "Quiet dwarf" to { p: Planet -> p.size == "dwarf" && p.moons == 0 },
        "Blue-sun giant" to { p: Planet -> p.size == "giant" && p.sun == "blue" })

    fun contractBoard(day: String): List<String> =
        contracts.shuffled(rng("contracts:$day")).take(3).map { it.first }
}

object Palettes {
    val all: List<IntArray> = listOf(
        intArrayOf(0x3A245C, 0x704296, 0xBE78C8, 0xF0D2EB),
        intArrayOf(0x0A2A4A, 0x105C8C, 0x2AA0BE, 0xBEF0EB),
        intArrayOf(0x3E1812, 0x8C341C, 0xDC6E30, 0xFFCD8C),
        intArrayOf(0x183422, 0x346E3E, 0x78B460, 0xE1F0BE),
        intArrayOf(0x54243A, 0xA04A68, 0xE28CA8, 0xFCE2E8),
        intArrayOf(0x1E3A56, 0x548AB2, 0xA4D6EB, 0xF5FCFF),
        intArrayOf(0x5C4020, 0xA8763A, 0xE2B268, 0xFCECC4),
        intArrayOf(0x082228, 0x0E5C60, 0x26A89E, 0xBEF5E1))
    val sunRgb = mapOf("white" to 0xF5F5EB, "yellow" to 0xFFD678, "orange" to 0xFFA050,
        "red" to 0xFF5F55, "blue" to 0x82B4FF)
}

class PlanetView(context: Context) : View(context) {
    var planet: Planet? = null
        set(value) { field = value; invalidate() }
    private val paint = Paint()

    override fun onMeasure(w: Int, h: Int) {
        val width = MeasureSpec.getSize(w)
        setMeasuredDimension(width, (width * 0.95f).toInt())
    }

    override fun onDraw(canvas: Canvas) {
        super.onDraw(canvas)
        val p = planet ?: return
        val w = width.toFloat(); val h = height.toFloat()
        paint.color = 0xFF0B0E1A.toInt(); canvas.drawRect(0f, 0f, w, h, paint)
        // stars, deterministic per seed
        val starRng = Random(p.seed.hashCode().toLong())
        paint.color = Color.WHITE
        repeat(90) {
            val x = starRng.nextFloat() * w; val y = starRng.nextFloat() * h
            paint.alpha = 60 + starRng.nextInt(160)
            canvas.drawRect(x, y, x + 3f, y + 3f, paint)
        }
        paint.alpha = 255
        // sun
        paint.color = (0xFF000000L or (Palettes.sunRgb[p.sun] ?: 0xFFFFFF).toLong()).toInt()
        canvas.drawCircle(w * 0.86f, h * 0.16f, w * 0.055f, paint)
        // planet: pixel grid with dither bands, sun-side rim
        val cx = w / 2f; val cy = h / 2f
        val radius = when (p.size) { "dwarf" -> w * 0.20f; "giant" -> w * 0.36f; else -> w * 0.29f }
        val cell = max(6f, radius / 22f)
        val pal = if (p.anomaly == "monochrome")
            intArrayOf(0x222222, 0x555555, 0x999999, 0xEEEEEE) else Palettes.all[p.palette]
        var gy = -radius
        while (gy < radius) {
            var gx = -radius
            while (gx < radius) {
                val d2 = gx * gx + gy * gy
                if (d2 < radius * radius) {
                    val band = ((gy / radius + 1f) * 3.2f +
                        ((gx.toInt() / cell.toInt() + gy.toInt() / cell.toInt()) % 2) * 0.35f)
                    var idx = band.toInt().coerceIn(0, 3)
                    if (gx > radius * 0.55f) idx = 3 // atmosphere rim toward sun
                    if (p.anomaly == "split" && gx > 0) idx = 3 - idx
                    if (p.anomaly == "hollow" && d2 < radius * radius * 0.25f) {
                        gx += cell; continue
                    }
                    paint.color = (0xFF000000L or pal[idx].toLong()).toInt()
                    canvas.drawRect(cx + gx, cy + gy, cx + gx + cell, cy + gy + cell, paint)
                }
                gx += cell
            }
            gy += cell
        }
        // rings
        if (p.rings) {
            paint.style = Paint.Style.STROKE; paint.strokeWidth = cell * 0.9f
            paint.color = (0xFF000000L or pal[2].toLong()).toInt(); paint.alpha = 200
            canvas.drawOval(cx - radius * 1.55f, cy - radius * 0.34f,
                cx + radius * 1.55f, cy + radius * 0.34f, paint)
            paint.alpha = 255; paint.style = Paint.Style.FILL
        }
        // moons
        paint.color = 0xFFD8DCE8.toInt()
        for (i in 0 until p.moons) {
            val angle = i * 1.13f + 0.4f
            val mx = cx + kotlin.math.cos(angle) * radius * 1.45f
            val my = cy + kotlin.math.sin(angle) * radius * 0.95f
            canvas.drawCircle(mx, my, cell * 1.1f, paint)
        }
        if (p.life) { // night-side lights
            paint.color = 0xFFFFE9A8.toInt()
            val lr = Random(p.seed.hashCode().toLong() + 7)
            repeat(14) {
                val x = cx - radius * 0.7f + lr.nextFloat() * radius * 0.8f
                val y = cy - radius * 0.5f + lr.nextFloat() * radius
                canvas.drawRect(x, y, x + 4f, y + 4f, paint)
            }
        }
    }
}

class MainActivity : Activity() {
    private lateinit var planetView: PlanetView
    private lateinit var info: TextView
    private lateinit var collection: TextView
    private lateinit var contractsView: TextView
    private lateinit var seedInput: EditText
    private var current: Planet = Generator.generate("arma-1")
    private var rollCount = 0

    private fun prefs() = getSharedPreferences("book", Context.MODE_PRIVATE)
    private fun savedSeeds(): MutableList<String> =
        (prefs().getString("seeds", "") ?: "").split("\n").filter { it.isNotBlank() }.toMutableList()

    private fun label(text: String, size: Float, color: Int = 0xFFE8E4F2.toInt()): TextView =
        TextView(this).apply {
            this.text = text; textSize = size; setTextColor(color)
            setPadding(24, 12, 24, 4)
        }

    private fun button(text: String, onClick: () -> Unit): Button =
        Button(this).apply {
            this.text = text; setOnClickListener { onClick() }
            setBackgroundColor(0xFF2A2140.toInt()); setTextColor(0xFFF0D2EB.toInt())
        }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setBackgroundColor(0xFF0B0E1A.toInt()); setPadding(16, 16, 16, 32)
        }
        root.addView(label("Planet Seed Hunter", 26f).apply { gravity = Gravity.CENTER })
        root.addView(label("by Mary and little sister Arcia 🖤", 13f, 0xFF9A92B8.toInt())
            .apply { gravity = Gravity.CENTER })

        planetView = PlanetView(this)
        root.addView(planetView)
        info = label("", 16f); root.addView(info)

        seedInput = EditText(this).apply {
            hint = "seed (blank = random roll)"; setTextColor(Color.WHITE)
            setHintTextColor(0xFF9A92B8.toInt())
        }
        root.addView(seedInput)

        val row = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        row.addView(button("Roll") { roll() },
            LinearLayout.LayoutParams(0, -2, 1f))
        row.addView(button("Keep favourite") { keep() },
            LinearLayout.LayoutParams(0, -2, 1f))
        root.addView(row)

        contractsView = label("", 14f, 0xFFBEF0EB.toInt()); root.addView(contractsView)
        root.addView(label("Collection book", 18f))
        collection = label("", 14f); root.addView(collection)

        setContentView(ScrollView(this).apply { addView(root) })
        show(current); refreshCollection(); refreshContracts()
    }

    private fun roll() {
        val typed = seedInput.text.toString().trim()
        val seed = if (typed.isNotEmpty()) typed
            else "roll-${System.currentTimeMillis()}-${++rollCount}"
        current = Generator.generate(seed)
        show(current); refreshContracts()
    }

    private fun show(p: Planet) {
        planetView.planet = p
        info.text = p.line() + "\nwhy rare: " +
            if (p.reasons.isEmpty()) "a quiet, common world" else p.reasons.joinToString(", ")
    }

    private fun keep() {
        val seeds = savedSeeds()
        if (current.seed !in seeds) {
            seeds.add(current.seed)
            prefs().edit().putString("seeds", seeds.joinToString("\n")).apply()
        }
        refreshCollection()
    }

    private fun refreshCollection() {
        val planets = savedSeeds().map { Generator.generate(it) }
            .sortedByDescending { it.oneIn }
        collection.text = if (planets.isEmpty())
            "No favourites yet. Roll, judge, keep."
        else planets.joinToString("\n\n") { it.line() }
    }

    private fun refreshContracts() {
        val day = java.time.LocalDate.now().toString()
        val board = Generator.contractBoard(day)
        contractsView.text = "Today's contracts:\n" + board.joinToString("\n") { name ->
            val test = Generator.contracts.first { it.first == name }.second
            (if (test(current)) "✓ " else "· ") + name
        }
    }
}
