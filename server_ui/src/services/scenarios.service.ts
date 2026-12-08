import { Injectable } from '@angular/core';
import { UUID } from '../types/uuid.type';
import { BaseApiService } from './base-api.service';


@Injectable({
    providedIn: 'root'
})
export class ScenariosService extends BaseApiService<any> {

    protected override endpoint: string = 'scenarios';

    public async start(id: UUID) {
        return await this.httpService.post<any>(`${this.endpoint}/${id}/start`);
    }

    public async stop(id: UUID) {
        return await this.httpService.post<any>(`${this.endpoint}/${id}/stop`);
    }

}
