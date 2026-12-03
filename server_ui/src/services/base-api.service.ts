import { Directive, Injectable, inject, input } from '@angular/core';
import { HttpService } from './http.service';
import { WebSystem, WebSystemNew } from '../types/web-system.type';
import { UUID } from '../types/uuid.type';


@Directive()
export abstract class BaseApiService<T> {

    protected abstract readonly endpoint: string;
    protected httpService = inject(HttpService);
    protected itemsList: T[] = []

    public get items() {
        return this.itemsList;
    }

    public async loadItems() {
        const response = await this.httpService.get<T[]>(`${this.endpoint}/`);
        if (response.status === 200) {
            this.itemsList = response.data;
            return this.itemsList;
        }
        return;
    }

    public async loadItem(id: UUID) {
        const response = await this.httpService.get<T>(`${this.endpoint}/${id}`);
        if (response.status === 200) {
            return response.data;
        }
        return;
    }

    public async addItem(data: WebSystemNew) {
        return await this.httpService.post<any>(`${this.endpoint}/add`, data);
    }

    public async deleteItem(id: UUID) {
        return await this.httpService.delete<any>(`${this.endpoint}/delete`, { params: { id: id } });
    }

    // public async putItem(id: UUID) {
    //     return await this.httpService.patch<any>('systems/delete', { params: { id: id } });
    // }

}
