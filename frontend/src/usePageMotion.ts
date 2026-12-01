import { useEffect } from 'react'
import type { RefObject } from 'react'
import gsap from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'

/** Animate intro elements on mount and reveal scroll sections when reduced motion is off. */
export function usePageMotion(
  scopeRef: RefObject<HTMLElement | null>,
  introSelector: string,
  scrollSelector?: string,
) {
  useEffect(() => {
    const scope = scopeRef.current
    if (!scope || typeof window === 'undefined' || typeof window.matchMedia !== 'function') return
    gsap.registerPlugin(ScrollTrigger)

    const mm = gsap.matchMedia()
    mm.add('(prefers-reduced-motion: no-preference)', () => {
      const ctx = gsap.context(() => {
        if (introSelector) {
          gsap.from(introSelector, {
            y: 18,
            opacity: 0,
            duration: 0.55,
            stagger: 0.08,
            ease: 'power2.out',
            clearProps: 'transform,opacity',
          })
        }
        if (scrollSelector) {
          gsap.utils.toArray<HTMLElement>(scrollSelector).forEach((el) => {
            gsap.from(el, {
              y: 20,
              opacity: 0,
              duration: 0.55,
              ease: 'power2.out',
              clearProps: 'transform,opacity',
              scrollTrigger: {
                trigger: el,
                start: 'top 88%',
                once: true,
              },
            })
          })
        }
      }, scope)
      return () => ctx.revert()
    })
    return () => mm.revert()
  }, [scopeRef, introSelector, scrollSelector])
}
