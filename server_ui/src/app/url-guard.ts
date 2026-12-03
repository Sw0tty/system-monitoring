import { inject } from '@angular/core';
import { CanActivateFn, Router } from '@angular/router';


const UUID_REGEX = /^[0-9a-f]{8}-[0-9a-f]{4}-[1-5][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i;

export const uuidGuard: CanActivateFn = (route) => {
  const router = inject(Router);
  const id = route.paramMap.get('id');

  if (id && UUID_REGEX.test(id)) {
    return true;
  }

  return router.createUrlTree(['/']); 
};
