import { filter } from "rxjs";
import { Component, inject, OnInit, signal } from "@angular/core";
import { SHARED_UI } from "../../app/shared-ui";
import { NzFlexModule } from "ng-zorro-antd/flex";
import { TasksService } from "../../services/tasks.service";
import { IAction } from "../app-content-layout/app-content-layout.component";
import { AddTaskModalComponent } from "../add-task-modal/add-task-modal.component";
import { TaskModalService } from "../add-task-modal/add-task-modal.service";
import { TaskCardComponent } from "./components/task-card/task-card.component";


@Component({
    selector: 'tasks-templates-list',
    templateUrl: './tasks-templates-list.component.html',
    styleUrl: './tasks-templates-list.component.scss',
    imports: [
        SHARED_UI,
        NzFlexModule,
        AddTaskModalComponent,
        TaskCardComponent,
    ],
})
export class TasksTemplatesListComponent implements OnInit {
    
    private tasksService = inject(TasksService);
    private taskModalService = inject(TaskModalService);
    public isLoading = signal<boolean>(false);
    readonly isAddModalVisible = signal<boolean>(false);
    readonly isAddModalLoading = signal<boolean>(false);
    public taskFunctions: any = [];

    readonly headerActions: IAction[] = [
        {
            id: 1,
            title: "+ Add",
            func: () => this.openTaskModal()
        }
    ];


    public get tasks() {
        return this.tasksService.items;
    }

    public async ngOnInit(): Promise<void> {
        await this.loadItems();
    }

    public async loadItems(): Promise<void> {
        this.isLoading.set(true);
        await this.tasksService.loadItems();
        this.taskFunctions = (await this.tasksService.getCommands()).data;
        this.isLoading.set(false);
    }

    public openAddTaskModal() {
        this.isAddModalVisible.set(true);
    }

    public closeAddTaskModal() {
        this.isAddModalVisible.set(true);
    }

    public async addTaskHandler(task: any) {
        // 
    }

    openTaskModal(): void {
        const taskData: any = null;
        this.taskModalService.openEditModal(this.taskFunctions, taskData)
        .pipe(
            filter(result => !!result) 
        )
        .subscribe(formValue => {
            console.log('Данные из модалки:', formValue);
            this.tasksService.addItem(formValue).then(() => {
                this.loadItems()
            })
        });
    }

}
