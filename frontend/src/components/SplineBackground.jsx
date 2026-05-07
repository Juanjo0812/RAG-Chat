import React, { Suspense, lazy, useEffect, useRef } from 'react';

const Spline = lazy(() => import('@splinetool/react-spline'));

/**
 * 3D Robot rendered as a background layer behind the chat content.
 *
 * Spline's runtime uses PointerEvents (pointermove) for mouse tracking.
 * Since CSS pointer-events:none blocks native hit-testing, we capture
 * pointermove on the document and dispatch synthetic PointerEvents
 * directly to the canvas with correct offset coordinates.
 */
export default function SplineBackground() {
  const containerRef = useRef(null);

  useEffect(() => {
    // Small delay to let the Spline canvas mount
    const timerId = setTimeout(() => {
      const canvas = containerRef.current?.querySelector('canvas');
      if (!canvas) return;

      function forwardPointer(e) {
        const rect = canvas.getBoundingClientRect();

        canvas.dispatchEvent(
          new PointerEvent('pointermove', {
            clientX: e.clientX,
            clientY: e.clientY,
            screenX: e.screenX,
            screenY: e.screenY,
            offsetX: e.clientX - rect.left,
            offsetY: e.clientY - rect.top,
            movementX: e.movementX,
            movementY: e.movementY,
            pointerId: 1,
            pointerType: 'mouse',
            bubbles: false,
            cancelable: false,
          })
        );
      }

      document.addEventListener('pointermove', forwardPointer, { passive: true });

      // Store cleanup ref
      canvas._cleanupForward = () =>
        document.removeEventListener('pointermove', forwardPointer);
    }, 3000);

    return () => {
      clearTimeout(timerId);
      const canvas = containerRef.current?.querySelector('canvas');
      canvas?._cleanupForward?.();
    };
  }, []);

  return (
    <div className="spline-bg" aria-hidden="true" ref={containerRef}>
      <Suspense fallback={null}>
        <Spline scene="https://prod.spline.design/0Wj37qQ9S2e8JhL4/scene.splinecode" />
      </Suspense>
    </div>
  );
}
