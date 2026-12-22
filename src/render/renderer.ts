import * as THREE from 'three';
import type { Look } from './looks';

/** True when this browser can give us a WebGL context at all. */
export function webglAvailable(): boolean {
  try {
    const canvas = document.createElement('canvas');
    return canvas.getContext('webgl2') !== null || canvas.getContext('webgl') !== null;
  } catch {
    return false;
  }
}

/**
 * A renderer that draws at a fraction of the window's resolution and lets the browser
 * scale it up with hard pixel edges. The fraction comes from the look.
 */
export function createRenderer(canvas: HTMLCanvasElement, look: Look): THREE.WebGLRenderer {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: look.pixelScale === 1 });
  renderer.setPixelRatio(1 / look.pixelScale);
  canvas.style.imageRendering = 'pixelated';
  canvas.style.display = 'block';
  canvas.style.width = '100%';
  canvas.style.height = '100%';
  return renderer;
}

/** Match the renderer and camera to the window. Call on start and on every resize. */
export function fitToWindow(renderer: THREE.WebGLRenderer, camera: THREE.PerspectiveCamera): void {
  const width = window.innerWidth;
  const height = window.innerHeight;
  renderer.setSize(width, height, false);
  camera.aspect = width / Math.max(1, height);
  camera.updateProjectionMatrix();
}

export function createCamera(): THREE.PerspectiveCamera {
  return new THREE.PerspectiveCamera(72, 1, 0.05, 400);
}
