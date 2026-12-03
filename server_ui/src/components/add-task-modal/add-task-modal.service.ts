import { inject, Injectable } from "@angular/core";
import { NonNullableFormBuilder, Validators } from "@angular/forms";
import { NzModalService } from "ng-zorro-antd/modal";
import { Observable } from "rxjs";
import { UniversalFormModalComponent } from "../universal-form-modal/universal-form-modal.component";
import { AddTaskModalComponent } from "./add-task-modal.component";


@Injectable({ providedIn: 'root' })
export class TaskModalService {
    private readonly modal = inject(NzModalService);
    private readonly fb = inject(NonNullableFormBuilder);

    openEditModal(taskFunctions: any, data?: any): Observable<any | undefined> {
        const form = this.fb.group({
            id: [null, []],
            name: ['', [Validators.required]],
            action_code: [null, [Validators.required]],
            description: [null, []],
        });

        if (data) {
            form.patchValue(data);
        }

        const modalRef = this.modal.create({
            nzTitle: data ? 'Редактирование' : 'Создание',
            nzContent: UniversalFormModalComponent,
            nzFooter: null,
            nzData: {
                form,
                component: AddTaskModalComponent,
                data: { taskFunctions: taskFunctions }
            }
        });

        return modalRef.afterClose;
    }
}
