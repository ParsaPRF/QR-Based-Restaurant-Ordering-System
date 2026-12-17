import { useEffect, useRef } from 'react'
import { Leaf, Recycle, Sprout } from 'lucide-react'

import './GaiaHero.css'

export default function GaiaHero() {

const stageRef = useRef(null)
const maskRef = useRef(null)

useEffect(() => {
  const stage = stageRef.current
  const mask = maskRef.current

  if (!stage || !mask) return

  let frameId
  let currentX = 0
  let currentY = 0
  let targetX = 0
  let targetY = 0
  let lastInput = performance.now()
  let baseBeta = null
  let baseGamma = null

  const clamp = (value, min, max) =>
    Math.max(min, Math.min(max, value))

  const handlePointerMove = (event) => {
    if (event.pointerType === 'touch') return

    const rect = stage.getBoundingClientRect()

    const x = (event.clientX - rect.left) / rect.width
    const y = (event.clientY - rect.top) / rect.height

    targetY = clamp((x - 0.5) * 16, -8, 8)
    targetX = clamp((0.5 - y) * 12, -6, 6)

    lastInput = performance.now()
  }

  const handlePointerLeave = () => {
    targetX = 0
    targetY = 0
    lastInput = performance.now()
  }

  const handleOrientation = (event) => {
    if (event.beta === null || event.gamma === null) return

    if (baseBeta === null) {
      baseBeta = event.beta
      baseGamma = event.gamma
      return
    }

    targetY = clamp((event.gamma - baseGamma) / 25 * 7, -7, 7)
    targetX = clamp((event.beta - baseBeta) / 25 * 6, -6, 6)

    lastInput = performance.now()
  }

  const enableGyroscope = async () => {
    const orientation = window.DeviceOrientationEvent

    if (!orientation) return

    if (typeof orientation.requestPermission === 'function') {
      try {
        const permission = await orientation.requestPermission()
        if (permission === 'granted') {
          window.addEventListener('deviceorientation', handleOrientation)
        }
      } catch {
        // Gyroscope permission was denied or unavailable.
      }
    } else {
      window.addEventListener('deviceorientation', handleOrientation)
    }
  }

  const animate = () => {
    if (performance.now() - lastInput > 1400) {
      targetX = 0
      targetY = 0
    }

    currentX += (targetX - currentX) * 0.09
    currentY += (targetY - currentY) * 0.09

    mask.style.transform =
      `perspective(900px) rotateX(${currentX}deg) rotateY(${currentY}deg)`

    frameId = requestAnimationFrame(animate)
  }

  stage.addEventListener('pointermove', handlePointerMove)
  stage.addEventListener('pointerleave', handlePointerLeave)
  stage.addEventListener('pointerdown', enableGyroscope)

  if (
    'DeviceOrientationEvent' in window &&
    typeof window.DeviceOrientationEvent.requestPermission !== 'function'
  ) {
    window.addEventListener('deviceorientation', handleOrientation)
  }

  frameId = requestAnimationFrame(animate)

  return () => {
    cancelAnimationFrame(frameId)
    stage.removeEventListener('pointermove', handlePointerMove)
    stage.removeEventListener('pointerleave', handlePointerLeave)
    stage.removeEventListener('pointerdown', enableGyroscope)
    window.removeEventListener('deviceorientation', handleOrientation)
  }
}, [])

  return (
    <section className="gaia-hero" aria-labelledby="gaia-hero-title">
      <div className="gaia-hero__intro">
        <span className="gaia-hero__eyebrow">BOTANICAL KITCHEN</span>
        <h1 id="gaia-hero-title">طعم طبیعت، ریشه‌های عمیق.</h1>
        <p>GOOD FOOD. DEEPER ROOTS.</p>
      </div>

      <div className="gaia-hero__stage" aria-label="ماسک GAIA ROOTS" ref={stageRef} >
        <div className="gaia-hero__glow" aria-hidden="true" />
        <div className="gaia-hero__mask-wrap" ref={maskRef} >
          <img
            className="gaia-hero__mask"
            src="/images/gaia-mask.webp"
            alt="ماسک نگهبان طبیعت GAIA ROOTS"
            width="1273"
            height="944"
            fetchPriority="high"
            draggable="false"
          />
        </div>
      </div>

      <div className="gaia-hero__benefits">
        <div><Leaf size={17} aria-hidden="true" /><span>مواد اولیه تازه</span></div>
        <div><Sprout size={17} aria-hidden="true" /><span>انتخاب‌های گیاهی</span></div>
        <div><Recycle size={17} aria-hidden="true" /><span>با احترام به طبیعت</span></div>
      </div>
    </section>
  )
}
